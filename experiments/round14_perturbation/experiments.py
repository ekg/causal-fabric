"""Exact diagnostic sections: baseline reproduction, perturbation, damage repair.

All outcomes are exact Boolean/integer computations inside declared finite caps.
Outcome labels are operational and carry no biological-agency claim.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from . import constructs, core

# ---------------------------------------------------------------------------
# Generic reference rows and row operations
# ---------------------------------------------------------------------------


def background_at(spec: Dict[str, object], t: int) -> int:
    bg = spec["background"]
    return core.background_row(
        str(bg["word"]),
        int(bg["s"]),
        int(spec["t0"]) + t,
        int(spec["n"]),
        int(spec["phi"]),
    )


def ring_mask_interval(start: int, length: int, n: int) -> int:
    mask = 0
    for j in range(length):
        mask |= 1 << ((start + j) % n)
    return mask


def line_mask_interval(start: int, length: int, n: int) -> int:
    mask = 0
    for j in range(length):
        pos = start + j
        if 0 <= pos < n:
            mask |= 1 << pos
    return mask


def apply_world_op(
    spec: Dict[str, object], row: int, t: int, op: Dict[str, object]
) -> int:
    """Apply a declared deterministic row operation at time ``t``."""
    n = int(spec["n"])
    geometry = spec["geometry"]
    kind = op["op"]
    if kind == "flip_cells":
        out = row
        for c in op["cells"]:
            idx = int(c) % n if geometry == "ring" else int(c)
            if 0 <= idx < n:
                out ^= 1 << idx
        return out
    if kind == "set_cell_values":
        out = row
        for c, val in op["values"].items():
            idx = int(c) % n if geometry == "ring" else int(c)
            if 0 <= idx < n:
                if int(val):
                    out |= 1 << idx
                else:
                    out &= ~(1 << idx)
        return out
    if kind == "flip_region":
        a = int(op["start"])
        L = int(op["length"])
        mask = (
            ring_mask_interval(a, L, n)
            if geometry == "ring"
            else line_mask_interval(a, L, n)
        )
        return row ^ mask
    if kind == "erase_region_to_background":
        a = int(op["start"])
        L = int(op["length"])
        mask = (
            ring_mask_interval(a, L, n)
            if geometry == "ring"
            else line_mask_interval(a, L, n)
        )
        bg = background_at(spec, t)
        return (row & ~mask) | (bg & mask)
    if kind == "set_region_to_phase":
        if geometry != "ring":
            raise ValueError("set_region_to_phase is ring-only")
        a = int(op["start"])
        L = int(op["length"])
        phi = int(op["phase"])
        pats = core.phase_patterns(str(spec["background"]["word"]), n)[0]
        pat = pats[phi % len(pats)]
        mask = ring_mask_interval(a, L, n)
        return (row & ~mask) | (pat & mask)
    if kind == "move_defects":
        k = int(op["shift"])
        bg = background_at(spec, t)
        D = row ^ bg
        if geometry == "ring":
            D = core.shift_int(D, k, n)
        else:
            D = constructs.shift_mask(D, k, n)
        return bg ^ D
    raise ValueError(f"unknown op kind {kind}")


def _line_evolve_from(
    spec: Dict[str, object], row: int, t_start: int, horizon: int
) -> List[int]:
    bg = spec["background"]
    n = int(spec["n"])
    phi = int(spec["phi"])
    t0 = int(spec["t0"])
    rows = list(spec["reference_rows"][:t_start])
    rows.append(row)
    cur = row
    for t in range(t_start, horizon):
        left, right = core.background_padding(
            str(bg["word"]), int(bg["s"]), t0 + t, n, phi
        )
        cur = core.line_step(cur, int(spec["rule"]), n, left, right)
        rows.append(cur)
    return rows


def _ring_evolve_from(
    spec: Dict[str, object], row: int, t_start: int, horizon: int
) -> List[int]:
    n = int(spec["n"])
    rule = int(spec["rule"])
    rows = list(spec["reference_rows"][:t_start])
    rows.append(row)
    cur = row
    for _ in range(t_start, horizon):
        cur = core.ring_step(cur, rule, n)
        rows.append(cur)
    return rows


def classify_line(
    spec: Dict[str, object],
    pert_rows: Sequence[int],
    t_start: int,
    horizon: int,
) -> Dict[str, object]:
    n = int(spec["n"])
    cap = int(spec["mode_width_cap"])
    ref_rows = spec["reference_rows"]
    identical_all = True
    defects_matching_base = True
    max_span = 0
    first_exact = None
    first_class = None
    first_class_shift = None
    first_empty = None
    initial_class = False
    initial_class_shift = None
    first_boundary_touch = None
    base_defects_all = []
    for t in range(t_start, horizon + 1):
        row = int(pert_rows[t])
        ref = int(ref_rows[t])
        if row != ref:
            identical_all = False
        D = constructs.line_defect(spec, row, t)
        R = constructs.line_defect(spec, ref, t)
        base_defects_all.append(D)
        if D == 0 and first_empty is None:
            first_empty = t
        if (D & 1) or (D & (1 << (n - 1))):
            if first_boundary_touch is None:
                first_boundary_touch = t
        if row == ref and t > t_start and first_exact is None:
            first_exact = t
        if row == ref and t == t_start:
            # perturbation mask had no effect at the operation time
            pass
        cls, shift = _line_class_witness(spec, row, t, ref)
        if t == t_start and cls:
            initial_class = True
            initial_class_shift = shift
        if t > t_start and cls and first_class is None:
            first_class = t
            first_class_shift = shift
        span = core.support_summary(D, n)["span"]
        if span > max_span:
            max_span = span
    final_D = constructs.line_defect(
        spec, int(pert_rows[horizon]), horizon
    )
    final_sum = core.support_summary(final_D, n)
    # Round-13-style outcome, defined independently of our restoration checks.
    ref_defects = [
        constructs.line_defect(spec, int(ref_rows[t]), t)
        for t in range(t_start, horizon + 1)
    ]
    identical_to_base = base_defects_all == ref_defects
    if identical_to_base:
        r13_outcome = "identical"
    elif final_sum["count"] == 0:
        r13_outcome = "annihilates"
    elif max_span <= cap:
        r13_outcome = "bounded_other"
    else:
        r13_outcome = "spreading"
    # Main operational outcome precedence.
    if identical_all:
        outcome = "identical_no_effect"
        first_exact = None
        first_class = None
        first_class_shift = None
        initial_class = False
        initial_class_shift = None
    elif initial_class:
        outcome = "initial_class_member"
        first_exact = None
        first_class = None
        first_class_shift = None
    elif first_exact is not None:
        outcome = "restored_exact"
    elif first_class is not None:
        outcome = "restored_class"
    elif first_empty is not None:
        outcome = "annihilated_to_background"
    elif max_span <= cap:
        outcome = "bounded_other"
    else:
        outcome = "spreading"
    restored = (
        (not identical_all)
        and (not initial_class)
        and ((first_exact is not None) or (first_class is not None))
    )
    return {
        "outcome": outcome,
        "round13_style_outcome": r13_outcome,
        "restored": restored,
        "identical_all_times": identical_all,
        "initial_class_member": initial_class,
        "initial_class_shift": initial_class_shift,
        "first_exact_return_time": first_exact,
        "first_class_return_time": first_class,
        "class_return_shift": first_class_shift,
        "first_annihilation_time": first_empty,
        "first_window_boundary_touch_time": first_boundary_touch,
        "window_boundary_touched": first_boundary_touch is not None,
        "max_defect_span": max_span,
        "final_defect_count": final_sum["count"],
        "final_defect_span": final_sum["span"],
        "final_support_first10": final_sum["positions"][:10],
        "final_row_sha256": core.sha256_text(
            core.int_to_word(int(pert_rows[horizon]), n)
        ),
    }


def _line_class_witness(
    spec: Dict[str, object], row: int, t: int, reference_row: int
) -> Tuple[bool, Optional[int]]:
    kind = spec["target"]["kind"]
    D = constructs.line_defect(spec, row, t)
    if kind == "mode_shape":
        R = constructs.line_defect(spec, reference_row, t)
        for k in spec["target"]["gauge_shifts"]:
            if constructs.shift_mask(R, int(k), int(spec["n"])) == D:
                return True, int(k)
        return False, None
    if kind == "single_defect":
        return core.popcount(D) == 1, None
    raise ValueError(f"unknown line target kind {kind}")


def classify_ring(
    spec: Dict[str, object],
    pert_rows: Sequence[int],
    t_start: int,
    horizon: int,
) -> Dict[str, object]:
    n = int(spec["n"])
    ref_rows = spec["reference_rows"]
    identical_all = True
    initial_class = False
    first_exact = None
    first_class = None
    first_class_witness = None
    first_background = None
    background_rows = spec.get("background_rows") or set()
    for t in range(t_start, horizon + 1):
        row = int(pert_rows[t])
        ref = int(ref_rows[t])
        if row != ref:
            identical_all = False
        if row == ref and t > t_start and first_exact is None:
            first_exact = t
        cls = constructs.ring_target_class(spec, row, t, ref)
        if t == t_start and cls:
            initial_class = True
        if t > t_start and cls and first_class is None:
            first_class = t
            if spec.get("target_lookup") is not None and row in spec["target_lookup"]:
                cyc_idx, shift = spec["target_lookup"][row]
                first_class_witness = {
                    "cycle_phase": cyc_idx,
                    "spatial_shift": shift,
                    "exact_same_time_and_coords": row == ref,
                }
        if row in background_rows and first_background is None:
            first_background = t
    # Exact cycle detection over the perturbed segment (row identity, no gauge).
    cycle_info = None
    seen: Dict[int, int] = {}
    cyc_rows: List[int] = []
    found = False
    for t in range(t_start, horizon + 1):
        row = int(pert_rows[t])
        if row in seen:
            tau = seen[row]
            period = t - tau
            cyc_rows = [int(pert_rows[u]) for u in range(tau, t)]
            cycle_info = {
                "kind": "cycle",
                "transient_from_start": tau - t_start,
                "period": period,
                "canonical_classes_in_cycle": len(
                    {core.min_rotation(r, n) for r in cyc_rows}
                ),
                "cycle_popcounts_unique": sorted(
                    {core.popcount(r) for r in cyc_rows}
                ),
            }
            found = True
            break
        seen[row] = t
    if not found:
        cycle_info = {
            "kind": "cap_no_cycle",
            "horizon": horizon,
            "rows_generated": horizon - t_start + 1,
        }
    if identical_all:
        outcome = "identical_no_effect"
        first_exact = None
        first_class = None
        first_class_witness = None
        initial_class = False
    elif initial_class:
        outcome = "initial_class_member"
        first_exact = None
        first_class = None
        first_class_witness = None
    elif first_exact is not None:
        outcome = "restored_exact"
    elif first_class is not None:
        outcome = "restored_class"
    elif first_background is not None:
        outcome = "decayed_to_background"
    elif cycle_info["kind"] == "cycle":
        outcome = "other_cycle"
    else:
        outcome = "cap_no_cycle"
    restored = (
        (not identical_all)
        and (not initial_class)
        and ((first_exact is not None) or (first_class is not None))
    )
    final_row = int(pert_rows[horizon])
    return {
        "outcome": outcome,
        "restored": restored,
        "identical_all_times": identical_all,
        "initial_class_member": initial_class,
        "first_exact_return_time": first_exact,
        "first_class_return_time": first_class,
        "class_return_witness": first_class_witness,
        "first_background_time": first_background,
        "cycle": cycle_info,
        "final_popcount": core.popcount(final_row),
        "final_row_sha256": core.sha256_text(core.int_to_word(final_row, n)),
    }


def run_case(
    spec: Dict[str, object],
    op: Optional[Dict[str, object]],
    t_start: int,
    horizon: int,
) -> Dict[str, object]:
    """Apply ``op`` to the reference row at ``t_start`` and classify."""
    if horizon > int(spec["reference_horizon"]):
        raise ValueError(
            f"horizon {horizon} exceeds reference horizon for {spec['name']}"
        )
    row0 = int(spec["reference_rows"][t_start])
    if op is None:
        perturbed = row0
    else:
        perturbed = apply_world_op(spec, row0, t_start, op)
    if spec["geometry"] == "line":
        rows = _line_evolve_from(spec, perturbed, t_start, horizon)
        res = classify_line(spec, rows, t_start, horizon)
    else:
        rows = _ring_evolve_from(spec, perturbed, t_start, horizon)
        res = classify_ring(spec, rows, t_start, horizon)
    res["t_start"] = t_start
    res["horizon"] = horizon
    res["perturbed_initial_sha256"] = core.sha256_text(
        core.int_to_word(perturbed, int(spec["n"]))
    )
    res["base_initial_sha256"] = core.sha256_text(
        core.int_to_word(row0, int(spec["n"]))
    )
    if op is not None:
        res["op"] = op
    return res


# ---------------------------------------------------------------------------
# Baseline reproduction (Round-13 committed single-bit perturbation scans)
# ---------------------------------------------------------------------------


def _round13_style_outcome_from_scan(res: Dict[str, object]) -> str:
    return str(res["round13_style_outcome"])


def reproduce_round13_baselines(
    specs: Dict[str, Dict[str, object]],
    round13_data: Dict[str, object],
    bench_data: Dict[str, object],
) -> Dict[str, object]:
    glider = specs["r110_glider_line"]
    car = specs["r184_car_line"]
    horizon = int(constructs.CAPS["glider_perturbation_horizon"])
    # Rule-110 glider line flip scan
    glider_details = []
    for cell in constructs.CAPS["glider_line_baseline_cells"]:
        res = run_case(
            glider, {"op": "flip_cells", "cells": [int(cell)]}, 0, horizon
        )
        glider_details.append(
            {
                "flip_cell": int(cell),
                "outcome": res["outcome"],
                "round13_style_outcome": res["round13_style_outcome"],
                "final_defect_count": res["final_defect_count"],
                "final_defect_span": res["final_defect_span"],
                "max_defect_span": res["max_defect_span"],
                "final_support_first10": res["final_support_first10"],
                "identical_all_times": res["identical_all_times"],
                "restored": res["restored"],
                "first_exact_return_time": res["first_exact_return_time"],
                "first_class_return_time": res["first_class_return_time"],
            }
        )
    glider_counts: Dict[str, int] = {}
    for row in glider_details:
        key = str(row["round13_style_outcome"])
        glider_counts[key] = glider_counts.get(key, 0) + 1
    # Rule-184 car line flip scan
    car_h = int(constructs.CAPS["car_line_horizon"])
    car_details = []
    for cell in constructs.CAPS["car_line_baseline_cells"]:
        res = run_case(
            car, {"op": "flip_cells", "cells": [int(cell)]}, 0, car_h
        )
        car_details.append(
            {
                "flip_cell": int(cell),
                "outcome": res["outcome"],
                "round13_style_outcome": res["round13_style_outcome"],
                "final_defect_count": res["final_defect_count"],
                "final_defect_span": res["final_defect_span"],
                "max_defect_span": res["max_defect_span"],
                "final_support_first10": res["final_support_first10"],
                "identical_all_times": res["identical_all_times"],
                "restored": res["restored"],
            }
        )
    car_counts: Dict[str, int] = {}
    for row in car_details:
        key = str(row["round13_style_outcome"])
        car_counts[key] = car_counts.get(key, 0) + 1
    # Closed-form checks (our own exact computations)
    glider_ref = glider["reference_rows"]
    D0 = 0
    for pos in glider["defects"]:
        D0 |= 1 << int(pos)
    block_times = 0
    mismatches = 0
    cell_comparisons = 0
    for n_block in range(int(glider["reference_horizon"]) // 3 + 1):
        t = 3 * n_block
        predicted = constructs.shift_mask(D0, 2 * n_block, int(glider["n"]))
        observed = constructs.line_defect(glider, int(glider_ref[t]), t)
        block_times += 1
        cell_comparisons += int(glider["n"])
        if observed != predicted:
            mismatches += 1
    glider_closed_form = {
        "block_times": block_times,
        "cell_comparisons": cell_comparisons,
        "mismatches": mismatches,
        "closed_form": "D_{3n} = shift_{2n}(D_0)",
        "verified": mismatches == 0,
    }
    car_ref = car["reference_rows"]
    car_mismatches = 0
    car_block_times = 0
    car_cell_comparisons = 0
    D0_car = 1 << int(constructs.CAPS["car_line_defect"])
    for t in range(int(car["reference_horizon"]) + 1):
        predicted = constructs.shift_mask(D0_car, t, int(car["n"]))
        observed = constructs.line_defect(car, int(car_ref[t]), t)
        car_block_times += 1
        car_cell_comparisons += int(car["n"])
        if observed != predicted:
            car_mismatches += 1
    car_closed_form = {
        "block_times": car_block_times,
        "cell_comparisons": car_cell_comparisons,
        "mismatches": car_mismatches,
        "closed_form": "D_t = shift_t(D_0)",
        "verified": car_mismatches == 0,
    }
    # Compare against committed Round-13 and A4 bench scans.
    r13_glider = round13_data["level3_cybernetics"]["persistent_modes"][
        "rule110_glider"
    ]["perturbation_scan"]
    r13_car = round13_data["level3_cybernetics"]["persistent_modes"][
        "rule184_car"
    ]["perturbation_scan"]
    bench_glider = bench_data["constructs"]["rule110_glider"]["perturbation_scan"]
    bench_car = bench_data["constructs"]["rule184_car"]["perturbation_scan"]
    r13_glider_by_cell = {int(r["flip_cell"]): r for r in r13_glider["perturbations"]}
    r13_car_by_cell = {int(r["flip_cell"]): r for r in r13_car["perturbations"]}
    bench_glider_by_cell = {
        int(r["flip_cell"]): r for r in bench_glider["details"]
    }
    bench_car_by_cell = {int(r["flip_cell"]): r for r in bench_car["details"]}
    glider_r13_match = 0
    glider_bench_match = 0
    for row in glider_details:
        cell = int(row["flip_cell"])
        r13 = r13_glider_by_cell[cell]
        if (
            str(row["round13_style_outcome"]) == str(r13["outcome"])
            and int(row["final_defect_count"]) == int(r13["final_defect_count"])
            and int(row["max_defect_span"]) == int(r13["max_defect_span"])
        ):
            glider_r13_match += 1
        b = bench_glider_by_cell[cell]
        if (
            str(row["round13_style_outcome"]) == str(b["outcome"])
            and int(row["final_defect_count"]) == int(b["final_defect_count"])
            and int(row["max_defect_span"]) == int(b["max_defect_span"])
        ):
            glider_bench_match += 1
    car_r13_match = 0
    car_bench_match = 0
    for row in car_details:
        cell = int(row["flip_cell"])
        r13 = r13_car_by_cell[cell]
        if (
            str(row["round13_style_outcome"]) == str(r13["outcome"])
            and int(row["final_defect_count"]) == int(r13["final_defect_count"])
            and int(row["max_defect_span"]) == int(r13["max_defect_span"])
        ):
            car_r13_match += 1
        b = bench_car_by_cell[cell]
        bench_style = "annihilates" if b["outcome"] == "annihilates" else "bounded_other"
        if (
            str(row["round13_style_outcome"]) == bench_style
            and int(row["final_defect_count"]) == int(b["final_particle_count"])
            and int(row["max_defect_span"]) == int(b["max_span"])
        ):
            car_bench_match += 1
    return {
        "rule110_glider_line": {
            "declared": {
                "rule": 110,
                "background_word": glider["background"]["word"],
                "p": glider["background"]["p"],
                "s": glider["background"]["s"],
                "signed_s": glider["background"]["signed_s"],
                "defects": glider["defects"],
                "width": glider["n"],
                "horizon": horizon,
                "mode_width_cap": glider["mode_width_cap"],
                "flip_cells": list(constructs.CAPS["glider_line_baseline_cells"]),
            },
            "details": glider_details,
            "round13_style_outcome_counts": dict(sorted(glider_counts.items())),
            "restored_count": sum(1 for r in glider_details if r["restored"]),
            "identical_count": sum(
                1 for r in glider_details if r["identical_all_times"]
            ),
            "closed_form_check": glider_closed_form,
            "round13_comparison": {
                "committed_outcome_counts": r13_glider["outcome_counts"],
                "committed_restored_to_identical": r13_glider["restored_to_identical"],
                "per_cell_exact_matches": glider_r13_match,
                "per_cell_total": len(glider_details),
                "exact_match": glider_r13_match == len(glider_details),
            },
            "bench_comparison": {
                "bench_outcome_counts": bench_glider["outcome_counts"],
                "per_cell_exact_matches": glider_bench_match,
                "per_cell_total": len(glider_details),
                "exact_match": glider_bench_match == len(glider_details),
            },
        },
        "rule184_car_line": {
            "declared": {
                "rule": 184,
                "background_word": car["background"]["word"],
                "p": car["background"]["p"],
                "defects": car["defects"],
                "width": car["n"],
                "horizon": car_h,
                "mode_width_cap": car["mode_width_cap"],
                "flip_cells": list(constructs.CAPS["car_line_baseline_cells"]),
            },
            "details": car_details,
            "round13_style_outcome_counts": dict(sorted(car_counts.items())),
            "restored_count": sum(1 for r in car_details if r["restored"]),
            "identical_count": sum(
                1 for r in car_details if r["identical_all_times"]
            ),
            "closed_form_check": car_closed_form,
            "round13_comparison": {
                "committed_outcome_counts": r13_car["outcome_counts"],
                "committed_single_particle_mode_restored": r13_car[
                    "single_particle_mode_restored"
                ],
                "per_cell_exact_matches": car_r13_match,
                "per_cell_total": len(car_details),
                "exact_match": car_r13_match == len(car_details),
            },
            "bench_comparison": {
                "bench_outcome_counts": bench_car["outcome_counts"],
                "per_cell_exact_matches": car_bench_match,
                "per_cell_total": len(car_details),
                "exact_match": car_bench_match == len(car_details),
            },
        },
    }


# ---------------------------------------------------------------------------
# Perturbation families
# ---------------------------------------------------------------------------


def _counts(rows: Sequence[Dict[str, object]], key: str) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for row in rows:
        val = str(row[key])
        out[val] = out.get(val, 0) + 1
    return dict(sorted(out.items()))


def _compact_case(res: Dict[str, object], extra: Optional[Dict[str, object]] = None) -> Dict[str, object]:
    out = {
        "outcome": res["outcome"],
        "restored": res["restored"],
        "first_exact_return_time": res["first_exact_return_time"],
        "first_class_return_time": res["first_class_return_time"],
        "class_return_shift": res.get("class_return_shift"),
        "initial_class_member": res["initial_class_member"],
        "final_row_sha256": res["final_row_sha256"],
    }
    if "round13_style_outcome" in res:
        out["round13_style_outcome"] = res["round13_style_outcome"]
        out["max_defect_span"] = res["max_defect_span"]
        out["final_defect_count"] = res["final_defect_count"]
        out["final_defect_span"] = res["final_defect_span"]
        out["window_boundary_touched"] = res.get("window_boundary_touched", False)
        out["first_window_boundary_touch_time"] = res.get(
            "first_window_boundary_touch_time"
        )
    if "class_return_witness" in res:
        out["class_return_witness"] = res["class_return_witness"]
    if "first_background_time" in res:
        out["first_background_time"] = res["first_background_time"]
    if "cycle" in res:
        out["cycle"] = res["cycle"]
    if "final_popcount" in res:
        out["final_popcount"] = res["final_popcount"]
    if extra:
        out.update(extra)
    return out


def _flip_op(cells: Sequence[int]) -> Dict[str, object]:
    return {"op": "flip_cells", "cells": [int(c) for c in cells]}


def _set_values_op(values: Dict[int, int]) -> Dict[str, object]:
    return {
        "op": "set_cell_values",
        "values": {str(int(k)): int(v) for k, v in values.items()},
    }


def _flip_region_op(start: int, length: int) -> Dict[str, object]:
    return {"op": "flip_region", "start": int(start), "length": int(length)}


def _erase_region_op(start: int, length: int) -> Dict[str, object]:
    return {
        "op": "erase_region_to_background",
        "start": int(start),
        "length": int(length),
    }


def _phase_region_op(start: int, length: int, phase: int) -> Dict[str, object]:
    return {
        "op": "set_region_to_phase",
        "start": int(start),
        "length": int(length),
        "phase": int(phase),
    }


def _move_defects_op(shift: int) -> Dict[str, object]:
    return {"op": "move_defects", "shift": int(shift)}


def _ref_defect_positions(spec: Dict[str, object], t: int) -> List[int]:
    row = int(spec["reference_rows"][t])
    if spec["geometry"] == "line":
        D = constructs.line_defect(spec, row, t)
        return [i for i in range(int(spec["n"])) if (D >> i) & 1]
    bg = background_at(spec, t)
    D = row ^ bg
    return [i for i in range(int(spec["n"])) if (D >> i) & 1]


def _run_single_cell_scan(
    spec: Dict[str, object],
    cells: Sequence[int],
    horizon: int,
    t_start: int = 0,
) -> Dict[str, object]:
    details = []
    for cell in cells:
        res = run_case(spec, _flip_op([int(cell)]), t_start, horizon)
        details.append(_compact_case(res, {"flip_cell": int(cell)}))
    return {
        "cells": [int(c) for c in cells],
        "size": len(details),
        "t_start": t_start,
        "horizon": horizon,
        "details": details,
        "outcome_counts": _counts(details, "outcome"),
        "restored_count": sum(1 for r in details if r["restored"]),
        "initial_class_member_count": sum(
            1 for r in details if r["initial_class_member"]
        ),
    }


def _run_op_list(
    spec: Dict[str, object],
    ops: Sequence[Dict[str, object]],
    horizon: int,
) -> Dict[str, object]:
    details = []
    for op in ops:
        res = run_case(spec, op, 0, horizon)
        details.append(_compact_case(res, {"label": op.get("label", "")}))
    return {
        "horizon": horizon,
        "operations": details,
        "outcome_counts": _counts(details, "outcome"),
        "restored_count": sum(1 for r in details if r["restored"]),
        "initial_class_member_count": sum(
            1 for r in details if r["initial_class_member"]
        ),
    }


def _timed_family(
    spec: Dict[str, object],
    times: Sequence[int],
    horizon: int,
    cell_fn,
    family_name: str,
) -> Dict[str, object]:
    details = []
    for t in times:
        cell = int(cell_fn(t))
        res = run_case(spec, _flip_op([cell]), int(t), horizon)
        details.append(
            _compact_case(res, {"t_start": int(t), "flip_cell": cell})
        )
    return {
        "family": family_name,
        "times": [int(t) for t in times],
        "horizon": horizon,
        "details": details,
        "outcome_counts": _counts(details, "outcome"),
        "restored_count": sum(1 for r in details if r["restored"]),
        "initial_class_member_count": sum(
            1 for r in details if r["initial_class_member"]
        ),
    }


def run_perturbation_section(
    specs: Dict[str, Dict[str, object]],
    baseline: Dict[str, object],
) -> Dict[str, object]:
    out: Dict[str, object] = {}

    # ---------------- Rule-110 glider line ----------------
    glider = specs["r110_glider_line"]
    h_gl = int(constructs.CAPS["glider_perturbation_horizon"])
    extended = _run_single_cell_scan(
        glider, constructs.CAPS["glider_line_extended_cells"], h_gl
    )
    full_line = _run_single_cell_scan(glider, list(range(int(glider["n"]))), h_gl)
    cone_lo = h_gl
    cone_hi = int(glider["n"]) - 1 - h_gl
    cone_details = [
        row for row in full_line["details"] if cone_lo <= row["flip_cell"] <= cone_hi
    ]
    interior_restored = [
        row
        for row in cone_details
        if row["restored"] and not row.get("window_boundary_touched", False)
    ]
    boundary_restored = [
        row
        for row in full_line["details"]
        if row["restored"] and row.get("window_boundary_touched", False)
    ]
    full_line["boundary_touched_restored_count"] = len(boundary_restored)
    full_line["unflagged_restored_count"] = len(full_line["details"]) and sum(
        1
        for row in full_line["details"]
        if row["restored"] and not row.get("window_boundary_touched", False)
    )
    full_line["interior_causal_cone"] = {
        "cells": [cone_lo, cone_hi],
        "cell_count": len(cone_details),
        "declaration": "cells whose distance to both declared open-window "
        "boundaries exceeds the perturbation horizon (no boundary reach within "
        "the declared horizon)",
        "outcome_counts": _counts(cone_details, "outcome"),
        "restored_count": len(interior_restored),
        "boundary_touched_restored_total": len(boundary_restored),
        "note": "perturbations whose defect support touches a declared window "
        "boundary are flagged; their eventual return is absorption by the "
        "declared background-padded boundary, not an interior repair statement",
    }
    window = list(constructs.CAPS["glider_multi_bit_window"])
    pair_details = []
    for i in range(len(window)):
        for j in range(i + 1, len(window)):
            cells = [int(window[i]), int(window[j])]
            res = run_case(glider, _flip_op(cells), 0, h_gl)
            pair_details.append(_compact_case(res, {"cells": cells}))
    core_cells = list(constructs.CAPS["glider_multi_bit_triple_core"])
    triple_details = []
    for i in range(len(core_cells)):
        for j in range(i + 1, len(core_cells)):
            for k in range(j + 1, len(core_cells)):
                cells = [int(core_cells[i]), int(core_cells[j]), int(core_cells[k])]
                res = run_case(glider, _flip_op(cells), 0, h_gl)
                triple_details.append(_compact_case(res, {"cells": cells}))
    region_details = []
    for start in constructs.CAPS["glider_region_starts"]:
        for length in constructs.CAPS["glider_region_lengths"]:
            for kind, builder in (
                ("flip_region", _flip_region_op),
                ("erase_region_to_background", _erase_region_op),
            ):
                op = builder(int(start), int(length))
                op["label"] = f"{kind}@{start}+{length}"
                res = run_case(glider, op, 0, h_gl)
                region_details.append(
                    _compact_case(
                        res,
                        {
                            "kind": kind,
                            "start": int(start),
                            "length": int(length),
                        },
                    )
                )
    component_ops = []
    for pos in glider["defects"]:
        op = _flip_op([int(pos)])
        op["label"] = f"delete_defect_cell_{pos}"
        component_ops.append(op)
    for pos in (149, 157):
        op = _flip_op([int(pos)])
        op["label"] = f"add_defect_cell_{pos}"
        component_ops.append(op)
    for shift in (-14, -1, 1, 14):
        op = _move_defects_op(shift)
        op["label"] = f"move_defects_{shift}"
        component_ops.append(op)
    component = _run_op_list(glider, component_ops, h_gl)
    timed_times = [int(t) for t in constructs.CAPS["glider_timed_times"]]
    timed_comoving = _timed_family(
        glider,
        timed_times,
        h_gl,
        lambda t: (min(_ref_defect_positions(glider, t)) if _ref_defect_positions(glider, t) else 0),
        "flip_leftmost_reference_defect_at_t",
    )
    timed_fixed = _timed_family(
        glider, timed_times, h_gl, lambda t: 155, "flip_fixed_cell_155_at_t"
    )
    out["r110_glider_line"] = {
        "baseline_single_cell_from_reproduction": baseline["rule110_glider_line"][
            "round13_style_outcome_counts"
        ],
        "baseline_restored_count": baseline["rule110_glider_line"][
            "restored_count"
        ],
        "extended_single_cell": extended,
        "full_window_single_cell": full_line,
        "multi_bit_pairs": {
            "window": window,
            "size": len(pair_details),
            "details": pair_details,
            "outcome_counts": _counts(pair_details, "outcome"),
            "round13_style_outcome_counts": _counts(
                pair_details, "round13_style_outcome"
            ),
            "restored_count": sum(1 for r in pair_details if r["restored"]),
        },
        "multi_bit_triples": {
            "core_cells": core_cells,
            "size": len(triple_details),
            "details": triple_details,
            "outcome_counts": _counts(triple_details, "outcome"),
            "round13_style_outcome_counts": _counts(
                triple_details, "round13_style_outcome"
            ),
            "restored_count": sum(1 for r in triple_details if r["restored"]),
        },
        "region_scan": {
            "size": len(region_details),
            "details": region_details,
            "outcome_counts": _counts(region_details, "outcome"),
            "round13_style_outcome_counts": _counts(
                region_details, "round13_style_outcome"
            ),
            "restored_count": sum(1 for r in region_details if r["restored"]),
        },
        "component_ops": component,
        "timed_comoving": timed_comoving,
        "timed_fixed_cell": timed_fixed,
    }

    # ---------------- Rule-110 glider ring ----------------
    glider_ring = specs["r110_glider_ring"]
    h_gr = int(constructs.CAPS["glider_ring_horizon"])
    exact_cycle = core.find_exact_cycle(
        int(glider_ring["initial_row"]),
        110,
        int(glider_ring["n"]),
        int(constructs.CAPS["glider_ring_exact_cycle_horizon"]),
    )
    exact_cycle_info = {
        k: v
        for k, v in exact_cycle.items()
        if k not in ("rows", "cycle_row_sha256")
    }
    ring_scan = _run_single_cell_scan(
        glider_ring, constructs.CAPS["glider_ring_scan_cells"], h_gr
    )
    ring_full = _run_single_cell_scan(
        glider_ring, list(range(int(glider_ring["n"]))), h_gr
    )
    ring_ops = [
        _erase_region_op(150, 8),
        _flip_region_op(150, 8),
        _move_defects_op(14),
        _move_defects_op(7),
        _flip_op([152]),
        _flip_op([154]),
        _flip_op([155]),
    ]
    for idx, op in enumerate(ring_ops):
        op["label"] = [
            "erase_region_150_8",
            "flip_region_150_8",
            "move_defects_14_gauge",
            "move_defects_7_break_phase",
            "delete_defect_152",
            "delete_defect_154",
            "delete_defect_155",
        ][idx]
    ring_components = _run_op_list(glider_ring, ring_ops, h_gr)
    ring_timed = _timed_family(
        glider_ring,
        [0, 3, 6, 9, 12, 15],
        h_gr,
        lambda t: (min(_ref_defect_positions(glider_ring, t)) if _ref_defect_positions(glider_ring, t) else 0),
        "flip_leftmost_reference_defect_at_t",
    )
    out["r110_glider_ring"] = {
        "canonical_cycle": glider_ring["canonical_cycle"],
        "exact_cycle": exact_cycle_info,
        "target_rows_count": len(glider_ring["target_rows"]),
        "single_cell": ring_scan,
        "full_ring_single_cell": ring_full,
        "component_ops": ring_components,
        "timed": ring_timed,
    }

    # ---------------- Rule-110 two-interface separating pair ring ----------------
    ip = specs["r110_interface_pair_ring"]
    h_ip = int(constructs.CAPS["interface_pair_horizon"])
    ip_scan = _run_single_cell_scan(
        ip, constructs.CAPS["interface_pair_scan_cells"], h_ip
    )
    ip_ops = [
        _flip_region_op(278, 7),
        _erase_region_op(278, 7),
        _flip_region_op(298, 7),
        _erase_region_op(298, 7),
        _flip_op([281]),
        _erase_region_op(280, 2),
    ]
    for op, label in zip(
        ip_ops,
        [
            "flip_region_around_cut_281",
            "erase_region_around_cut_281",
            "flip_region_around_cut_302",
            "erase_region_around_cut_302",
            "flip_cut_cell_281",
            "erase_cut_cells_280_281",
        ],
    ):
        op["label"] = label
    ip_components = _run_op_list(ip, ip_ops, h_ip)
    ip_timed = _timed_family(
        ip,
        constructs.CAPS["interface_pair_timed_times"],
        h_ip,
        lambda t: 281,
        "flip_cell_281_at_t",
    )
    out["r110_interface_pair_ring"] = {
        "reference": {
            "initial_word_sha256": ip["initial_word_sha256"],
            "initial_row_matches_committed_ring1120": ip["initial_word_sha256"]
            == "08ac3fb98e9fdc97bb43fd29222ae5dc08cfbb3a8ce25f4b07eb97e0635e7bbe",
            "sample_times": ip["sample_times"],
            "diff_counts_at_sample_times": ip["diff_counts_at_sample_times"],
            "phase_delta": ip["phase_delta"],
            "interval_t0": constructs.CAPS["interface_pair_interval"],
        },
        "single_cell": ip_scan,
        "component_ops": ip_components,
        "timed": ip_timed,
    }

    # ---------------- Rule-184 car line ----------------
    car_line = specs["r184_car_line"]
    h_cl = int(constructs.CAPS["car_line_horizon"])
    car_line_ext = _run_single_cell_scan(
        car_line, constructs.CAPS["car_line_extended_cells"], h_cl
    )
    car_line_regions = []
    for start in (18, 20, 22):
        for length in (2, 3, 4):
            for kind, builder in (
                ("flip_region", _flip_region_op),
                ("erase_region_to_background", _erase_region_op),
            ):
                op = builder(start, length)
                op["label"] = f"{kind}@{start}+{length}"
                res = run_case(car_line, op, 0, h_cl)
                car_line_regions.append(
                    _compact_case(
                        res,
                        {"kind": kind, "start": start, "length": length},
                    )
                )
    car_line_component_ops = [
        _set_values_op({20: 0}),
        _set_values_op({30: 1}),
        _set_values_op({21: 1}),
        _set_values_op({20: 0, 30: 1}),
        _erase_region_op(20, 1),
    ]
    for op, label in zip(
        car_line_component_ops,
        [
            "delete_car_cell20",
            "add_extra_car_cell30",
            "add_adjacent_car_cell21",
            "move_car_20_to_30",
            "erase_car_region_len1",
        ],
    ):
        op["label"] = label
    car_line_components = _run_op_list(car_line, car_line_component_ops, h_cl)
    car_line_timed = _timed_family(
        car_line,
        [0, 10, 20, 30, 40],
        h_cl,
        lambda t: 20 + t,
        "delete_moving_car_at_t",
    )
    car_line_timed_add = []
    for t in (0, 10, 20, 30, 40):
        cell = 20 + t + 10
        op = _flip_op([cell])
        res = run_case(car_line, op, t, h_cl)
        car_line_timed_add.append(
            _compact_case(res, {"t_start": t, "flip_cell": cell})
        )
    out["r184_car_line"] = {
        "baseline_single_cell_from_reproduction": baseline["rule184_car_line"][
            "round13_style_outcome_counts"
        ],
        "baseline_restored_count": baseline["rule184_car_line"]["restored_count"],
        "extended_single_cell": car_line_ext,
        "region_scan": {
            "size": len(car_line_regions),
            "details": car_line_regions,
            "outcome_counts": _counts(car_line_regions, "outcome"),
            "round13_style_outcome_counts": _counts(
                car_line_regions, "round13_style_outcome"
            ),
            "restored_count": sum(1 for r in car_line_regions if r["restored"]),
        },
        "component_ops": car_line_components,
        "timed_delete_car": car_line_timed,
        "timed_add_token": {
            "times": [0, 10, 20, 30, 40],
            "horizon": h_cl,
            "details": car_line_timed_add,
            "outcome_counts": _counts(car_line_timed_add, "outcome"),
            "restored_count": sum(1 for r in car_line_timed_add if r["restored"]),
        },
    }

    # ---------------- Rule-184 car ring ----------------
    car_ring = specs["r184_car_ring"]
    h_cr = int(constructs.CAPS["car_ring_horizon"])
    car_ring_scan = _run_single_cell_scan(
        car_ring, constructs.CAPS["car_ring_all_cells"], h_cr
    )
    car_ring_regions = []
    for start in constructs.CAPS["car_ring_region_starts"]:
        for length in constructs.CAPS["car_ring_region_lengths"]:
            for kind, builder in (
                ("flip_region", _flip_region_op),
                ("erase_region_to_background", _erase_region_op),
            ):
                op = builder(int(start), int(length))
                op["label"] = f"{kind}@{start}+{length}"
                res = run_case(car_ring, op, 0, h_cr)
                car_ring_regions.append(
                    _compact_case(
                        res,
                        {
                            "kind": kind,
                            "start": int(start),
                            "length": int(length),
                        },
                    )
                )
    car_ring_component_ops = [
        _set_values_op({20: 0}),
        _set_values_op({30: 1}),
        _set_values_op({30: 1, 31: 1}),
        _set_values_op({20: 0, 30: 1}),
        _set_values_op({21: 1}),
    ]
    for op, label in zip(
        car_ring_component_ops,
        [
            "delete_car_cell20",
            "add_extra_car_cell30",
            "add_two_cars_cells30_31",
            "move_car_20_to_30",
            "add_adjacent_car_cell21",
        ],
    ):
        op["label"] = label
    car_ring_components = _run_op_list(car_ring, car_ring_component_ops, h_cr)
    car_ring_timed = _timed_family(
        car_ring,
        constructs.CAPS["car_ring_timed_times"],
        h_cr,
        lambda t: (20 + t) % int(car_ring["n"]),
        "delete_moving_car_at_t",
    )
    car_ring_timed_add = []
    for t in constructs.CAPS["car_ring_timed_times"]:
        cell = (20 + int(t) + 10) % int(car_ring["n"])
        res = run_case(car_ring, _flip_op([cell]), int(t), h_cr)
        car_ring_timed_add.append(
            _compact_case(res, {"t_start": int(t), "flip_cell": cell})
        )
    out["r184_car_ring"] = {
        "single_cell": car_ring_scan,
        "region_scan": {
            "size": len(car_ring_regions),
            "details": car_ring_regions,
            "outcome_counts": _counts(car_ring_regions, "outcome"),
            "restored_count": sum(1 for r in car_ring_regions if r["restored"]),
        },
        "component_ops": car_ring_components,
        "timed_delete_car": car_ring_timed,
        "timed_add_token": {
            "times": [int(t) for t in constructs.CAPS["car_ring_timed_times"]],
            "horizon": h_cr,
            "details": car_ring_timed_add,
            "outcome_counts": _counts(car_ring_timed_add, "outcome"),
            "restored_count": sum(1 for r in car_ring_timed_add if r["restored"]),
        },
    }

    # ---------------- Rule-184 alternating wall ring ----------------
    wall = specs["r184_alternating_wall_ring"]
    h_w = int(constructs.CAPS["alternating_wall_horizon"])
    wall_scan = _run_single_cell_scan(
        wall, constructs.CAPS["alternating_wall_all_cells"], h_w
    )
    wall_ops = [
        _erase_region_op(30, 10),
        _erase_region_op(30, 2),
        _flip_op([30, 31, 40, 41]),
        _flip_op([35]),
        _flip_op([20]),
    ]
    for op, label in zip(
        wall_ops,
        [
            "erase_opposite_domain_len10",
            "shrink_opposite_domain_len2",
            "move_interval_by2",
            "flip_cell_inside_interval",
            "flip_cell_outside_interval",
        ],
    ):
        op["label"] = label
    wall_components = _run_op_list(wall, wall_ops, h_w)
    wall_timed = []
    for t in (0, 5, 10, 15, 20, 25, 30):
        for cell in ((30 - t) % int(wall["n"]), 35):
            res = run_case(wall, _flip_op([cell]), int(t), h_w)
            wall_timed.append(
                _compact_case(
                    res, {"t_start": int(t), "flip_cell": int(cell)}
                )
            )
    out["r184_alternating_wall_ring"] = {
        "reference_cycle": wall["reference_cycle"],
        "single_cell": wall_scan,
        "component_ops": wall_components,
        "timed": {
            "horizon": h_w,
            "details": wall_timed,
            "outcome_counts": _counts(wall_timed, "outcome"),
            "restored_count": sum(1 for r in wall_timed if r["restored"]),
        },
    }

    # ---------------- Rule-54 interface organization ring ----------------
    org = specs["r54_interface_org_ring"]
    h_org = int(constructs.CAPS["rule54_perturbation_horizon"])
    org_scan = _run_single_cell_scan(
        org, constructs.CAPS["rule54_single_cell_cells"], h_org
    )
    # Drop bulky per-cell hashes? Keep exact final hashes (25 KB scale).
    org_regions = []
    for start in constructs.CAPS["rule54_region_starts"]:
        for length in constructs.CAPS["rule54_region_lengths"]:
            for kind, builder in (
                ("flip_region", _flip_region_op),
                ("erase_region_to_background", _erase_region_op),
            ):
                op = builder(int(start), int(length))
                op["label"] = f"{kind}@{start}+{length}"
                res = run_case(org, op, 0, h_org)
                org_regions.append(
                    _compact_case(
                        res,
                        {
                            "kind": kind,
                            "start": int(start),
                            "length": int(length),
                        },
                    )
                )
    for start in constructs.CAPS["rule54_wall_region_starts"]:
        for kind, builder in (
            ("flip_region", _flip_region_op),
            ("erase_region_to_background", _erase_region_op),
        ):
            op = builder(int(start), 3)
            op["label"] = f"{kind}@{start}+3"
            res = run_case(org, op, 0, h_org)
            org_regions.append(
                _compact_case(
                    res,
                    {"kind": kind, "start": int(start), "length": 3},
                )
            )
    org_component_ops = [
        _phase_region_op(0, 320, 0),
        _phase_region_op(96, 56, 0),
        _phase_region_op(40, 56, 4),
        _phase_region_op(96, 4, 0),
        _phase_region_op(148, 4, 2),
        _phase_region_op(37, 7, 0),
        _phase_region_op(93, 7, 0),
        _phase_region_op(149, 7, 0),
        _phase_region_op(205, 7, 0),
        _phase_region_op(245, 7, 4),
        _flip_region_op(37, 7),
        _flip_region_op(93, 7),
        _flip_region_op(120, 4),
    ]
    org_component_labels = [
        "erase_all_walls_to_background",
        "erase_domain_96_152_to_phase0",
        "erase_domain_40_96_to_phase4",
        "shift_wall_96_to_100",
        "shift_wall_152_to_148",
        "replace_wall_region_40_to_phase0",
        "replace_wall_region_96_to_phase0",
        "replace_wall_region_152_to_phase0",
        "replace_wall_region_208_to_phase0",
        "replace_wall_region_248_to_phase4",
        "flip_wall_window_40",
        "flip_wall_window_96",
        "flip_domain_window_120",
    ]
    for op, label in zip(org_component_ops, org_component_labels):
        op["label"] = label
    org_components = _run_op_list(org, org_component_ops, h_org)
    org_timed = []
    for t in constructs.CAPS["rule54_timed_times"]:
        for cell in constructs.CAPS["rule54_timed_cells"]:
            res = run_case(
                org, _flip_op([int(cell)]), int(t), 650
            )
            org_timed.append(
                _compact_case(
                    res, {"t_start": int(t), "flip_cell": int(cell)}
                )
            )
    # Base cycle interface inventory across the certified 250-row cycle.
    inv_rows = []
    charges_series = []
    window = int(constructs.CAPS["rule54_interface_window"])
    for idx in range(int(org["cycle_rows_count"])):
        row = int(org["reference_rows"][idx])
        inv = core.interface_inventory(row, str(org["background"]["word"]), int(org["n"]), window)
        charges_series.append(inv["cluster_count"])
        inv_rows.append((inv["cluster_count"], inv["charge_multiset"]))
    free_count = sorted(
        {c for c, _ in inv_rows}, key=lambda c: (-sum(1 for x in charges_series if x == c), -c)
    )[0]
    free_multisets = {
        str(sorted(m.items()))
        for c, m in inv_rows
        if c == free_count
    }
    low_times = [t for t, c in enumerate(charges_series) if c < free_count]
    episodes = []
    run: List[int] = []
    for t in low_times:
        if run and t == run[-1] + 1:
            run.append(t)
        else:
            if run:
                episodes.append([run[0], run[-1]])
            run = [t]
    if run:
        episodes.append([run[0], run[-1]])
    base_cycle_inventory = {
        "window": window,
        "rows_checked": len(inv_rows),
        "count_distribution": {
            str(k): v
            for k, v in sorted(
                {c: charges_series.count(c) for c in set(charges_series)}.items()
            )
        },
        "free_interface_count": free_count,
        "free_time_multisets": sorted(free_multisets),
        "free_time_multiset_unique": len(free_multisets) == 1,
        "interaction_episode_count": len(episodes),
        "interaction_episodes": episodes,
    }
    out["r54_interface_org_ring"] = {
        "reference": {
            "initial_word_sha256": org["initial_word_sha256"],
            "matches_committed_initial_sha256": org["initial_word_sha256"]
            == constructs.RULE54_INITIAL_SHA256,
            "recurrence": org["recurrence"],
            "x250_row_sha256": org["x250_row_sha256"],
            "matches_committed_x250_sha256": org["x250_row_sha256"]
            == constructs.RULE54_X250_SHA256,
            "target_rows_count": len(org["target_rows"]),
            "cycle_rows": int(org["cycle_rows_count"]),
        },
        "base_cycle_inventory": base_cycle_inventory,
        "single_cell": org_scan,
        "region_scan": {
            "size": len(org_regions),
            "details": org_regions,
            "outcome_counts": _counts(org_regions, "outcome"),
            "restored_count": sum(1 for r in org_regions if r["restored"]),
            "initial_class_member_count": sum(
                1 for r in org_regions if r["initial_class_member"]
            ),
        },
        "component_ops": org_components,
        "timed": {
            "horizon": 650,
            "details": org_timed,
            "outcome_counts": _counts(org_timed, "outcome"),
            "restored_count": sum(1 for r in org_timed if r["restored"]),
        },
    }

    # ---------------- Rule-232 all-ones off-panel repair control ----------------
    r232 = specs["r232_all_ones_ring"]
    h_232 = int(constructs.CAPS["r232_horizon"])
    single_holes = _run_single_cell_scan(
        r232, list(range(int(constructs.CAPS["r232_ring_n"]))), h_232
    )
    pair_holes = []
    n232 = int(constructs.CAPS["r232_ring_n"])
    for start in range(n232):
        cells = sorted({start % n232, (start + 1) % n232})
        res = run_case(r232, _flip_op(cells), 0, h_232)
        pair_holes.append(_compact_case(res, {"cells": cells}))
    nonadjacent = []
    for cells in ([0, 2], [0, 5], [0, 8]):
        res = run_case(r232, _flip_op(cells), 0, h_232)
        nonadjacent.append(_compact_case(res, {"cells": cells}))
    blocks = []
    for start in (0, 4, 8, 12):
        for length in (2, 3, 4):
            cells = [(start + j) % n232 for j in range(length)]
            res = run_case(r232, _flip_op(cells), 0, h_232)
            blocks.append(
                _compact_case(res, {"start": start, "length": length, "cells": cells})
            )
    out["r232_all_ones_ring"] = {
        "single_holes": single_holes,
        "adjacent_pair_holes": {
            "size": len(pair_holes),
            "details": pair_holes,
            "outcome_counts": _counts(pair_holes, "outcome"),
            "restored_count": sum(1 for r in pair_holes if r["restored"]),
        },
        "nonadjacent_two_holes": {
            "details": nonadjacent,
            "outcome_counts": _counts(nonadjacent, "outcome"),
            "restored_count": sum(1 for r in nonadjacent if r["restored"]),
        },
        "block_holes": {
            "details": blocks,
            "outcome_counts": _counts(blocks, "outcome"),
            "restored_count": sum(1 for r in blocks if r["restored"]),
        },
    }
    return out


# ---------------------------------------------------------------------------
# Damage repair (declared component deletion / mutation)
# ---------------------------------------------------------------------------


def run_damage_section(
    specs: Dict[str, Dict[str, object]],
    perturbation: Dict[str, object],
) -> Dict[str, object]:
    """Damage repair summary uses explicit component operations from the
    perturbation section plus declared operational repair predicates."""
    out: Dict[str, object] = {}
    for name in (
        "r110_glider_line",
        "r110_glider_ring",
        "r110_interface_pair_ring",
        "r184_car_line",
        "r184_car_ring",
        "r184_alternating_wall_ring",
        "r54_interface_org_ring",
        "r232_all_ones_ring",
    ):
        out[name] = {
            "component_and_damage_ops": _damage_records(name, perturbation[name]),
            "declared_repair_predicate": (
                "repaired iff the perturbed trajectory returns to the declared "
                "target class strictly after the damage time (t > t_start, "
                "with first_exact_return_time/first_class_return_time positive); "
                "initial_class_member records damage that did not remove the "
                "class and is excluded from repair counts"
            ),
        }
    return out


def _damage_records(name: str, section: Dict[str, object]) -> Dict[str, object]:
    details: List[Dict[str, object]] = []
    if name == "r110_glider_line":
        for row in section["component_ops"]["operations"]:
            details.append(row)
        for row in section["region_scan"]["details"]:
            if row["kind"] == "erase_region_to_background":
                details.append(row)
        source = "component_ops + erase_region_to_background"
    elif name == "r110_glider_ring":
        details.extend(section["component_ops"]["operations"])
        source = "component_ops"
    elif name == "r110_interface_pair_ring":
        details.extend(section["component_ops"]["operations"])
        source = "component_ops"
    elif name == "r184_car_line":
        details.extend(section["component_ops"]["operations"])
        source = "component_ops"
    elif name == "r184_car_ring":
        details.extend(section["component_ops"]["operations"])
        source = "component_ops"
    elif name == "r184_alternating_wall_ring":
        details.extend(section["component_ops"]["operations"])
        source = "component_ops"
    elif name == "r54_interface_org_ring":
        details.extend(section["component_ops"]["operations"])
        source = "component_ops"
    elif name == "r232_all_ones_ring":
        details.extend(section["single_holes"]["details"])
        details.extend(section["adjacent_pair_holes"]["details"])
        details.extend(section["block_holes"]["details"])
        source = "single_holes + pair_holes + block_holes"
    else:
        raise ValueError(name)
    repaired = [row for row in details if row.get("first_exact_return_time") or row.get("first_class_return_time")]
    return {
        "source": source,
        "total_ops": len(details),
        "repaired_count": len(repaired),
        "outcome_counts": _counts(details, "outcome"),
        "initial_class_member_count": sum(
            1 for row in details if row.get("initial_class_member")
        ),
        "operations": details,
    }


# ---------------------------------------------------------------------------
# Environmental resource recruitment
# ---------------------------------------------------------------------------


def _rule54_base_pairs() -> List[Tuple[int, int]]:
    p = len(constructs.RULE54_BACKGROUND_WORD)
    ws = sorted(constructs.RULE54_WALLS)
    k = len(ws)
    phases: Dict[int, int] = {k - 1: constructs.RULE54_ANCHOR_PHASE % p}
    cur = constructs.RULE54_ANCHOR_PHASE % p
    for j in range(k - 1):
        cur = (cur + ws[j][1]) % p
        phases[j] = cur
    return [(ws[j][0], phases[j]) for j in range(k)]


def _build_phase_pairs(
    pairs: Sequence[Tuple[int, int]], word: str, n: int
) -> int:
    items = sorted(pairs)
    k = len(items)
    pats = core.phase_patterns(word, n)[0]
    p = len(word)
    x = 0
    for j, (a, ph) in enumerate(items):
        b = items[(j + 1) % k][0]
        if b <= a:
            b += n
        pat = pats[int(ph) % p]
        for idx in range(a, b):
            i = idx % n
            if (pat >> i) & 1:
                x |= 1 << i
    return x


def _insert_phase_droplet_pairs(
    pairs: Sequence[Tuple[int, int]],
    pos: int,
    length: int,
    charge: int,
    n: int,
    p: int,
) -> List[Tuple[int, int]]:
    """Replace ``[pos, pos+length)`` by phase ``phi+charge`` (cyclic)."""
    items = sorted(pairs)
    k = len(items)
    phi = None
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
    new_pairs.append((pos, (int(phi) + charge) % p))
    if end != pos:
        new_pairs.append((end, int(phi)))
    return sorted(new_pairs)


def _cycle_inventory_summary(
    rows: Sequence[int],
    cycle_start: int,
    cycle_period: int,
    word: str,
    n: int,
    window: int,
) -> Dict[str, object]:
    cycle_rows = list(rows[cycle_start : cycle_start + cycle_period])
    counts: List[int] = []
    multisets: Dict[int, set] = {}
    charge_vocab: set = set()
    for row in cycle_rows:
        inv = core.interface_inventory(row, word, n, window)
        c = int(inv["cluster_count"])
        counts.append(c)
        key = str(sorted(inv["charge_multiset"].items()))
        multisets.setdefault(c, set()).add(key)
        charge_vocab.update(inv["charge_multiset"].keys())
    freq = {c: counts.count(c) for c in set(counts)}
    free_count = sorted(freq.items(), key=lambda kv: (-kv[1], -kv[0]))[0][0]
    free_sets = sorted(multisets.get(free_count, set()))
    free_vocab: set = set()
    for text in free_sets:
        free_vocab.update(_parse_multiset_string(text).keys())
    max_count = max(counts) if counts else 0
    max_sets = sorted(multisets.get(max_count, set()))
    max_vocab: set = set()
    for text in max_sets:
        max_vocab.update(_parse_multiset_string(text).keys())
    low_times = [i for i, c in enumerate(counts) if c < free_count]
    episodes = []
    run: List[int] = []
    for t in low_times:
        if run and t == run[-1] + 1:
            run.append(t)
        else:
            if run:
                episodes.append([run[0], run[-1]])
            run = [t]
    if run:
        episodes.append([run[0], run[-1]])
    return {
        "rows_checked": len(cycle_rows),
        "count_distribution": {str(k): v for k, v in sorted(freq.items())},
        "free_interface_count": free_count,
        "free_time_multisets": free_sets,
        "free_time_multiset_unique": len(free_sets) == 1,
        "charge_vocabulary": sorted(charge_vocab),
        "free_time_charge_vocabulary": sorted(free_vocab),
        "max_interface_count": max_count,
        "rows_at_max_interface_count": counts.count(max_count),
        "max_count_multisets": max_sets,
        "max_count_multiset_unique": len(max_sets) == 1,
        "max_count_charge_vocabulary": sorted(max_vocab),
        "interaction_episode_count": len(episodes),
        "interaction_episodes": episodes,
    }


def _rule54_recruitment_case(
    base_pairs: Sequence[Tuple[int, int]],
    pos: int,
    length: int,
    charge: int,
    horizon: int,
    window: int,
    base_target_rows: set,
    base_free_count: int,
) -> Dict[str, object]:
    word = constructs.RULE54_BACKGROUND_WORD
    n = constructs.RULE54_RING_N
    p = len(word)
    pairs = _insert_phase_droplet_pairs(base_pairs, pos, length, charge, n, p)
    row = _build_phase_pairs(pairs, word, n)
    initial_inv = core.interface_inventory(row, word, n, window)
    expected_wall_count = len(pairs)
    expected_wall_multiset: Dict[str, int] = {}
    for _, _ph in pairs:
        pass
    # charges are phase differences along the cyclic pair list
    items = sorted(pairs)
    k = len(items)
    for j in range(k):
        cur_ph = int(items[j][1])
        nxt_ph = int(items[(j + 1) % k][1])
        q = (nxt_ph - cur_ph) % p
        key = f"Q{q}"
        expected_wall_multiset[key] = expected_wall_multiset.get(key, 0) + 1
    cyc = core.find_canonical_cycle(row, 54, n, horizon)
    rows = cyc.get("rows", [row])
    returns_to_base = any(int(r) in base_target_rows for r in rows[:horizon + 1])
    if cyc["kind"] == "cycle":
        tau = int(cyc["transient"])
        period = int(cyc["period"])
        inv_summary = _cycle_inventory_summary(
            rows, tau, period, word, n, window
        )
        free_count = int(inv_summary["free_interface_count"])
        free_multisets = inv_summary["free_time_multisets"]
        free_unique = bool(inv_summary["free_time_multiset_unique"])
        max_vocab = set(inv_summary["max_count_charge_vocabulary"])
        vocabulary_preserved = max_vocab.issubset({"Q1", "Q4"})
        charge_here = False
        baseline_present = False
        expected_multiset = expected_wall_multiset
        cycle_max_multiset = (
            _parse_multiset_string(inv_summary["max_count_multisets"][0])
            if len(inv_summary["max_count_multisets"]) == 1
            else None
        )
        if cycle_max_multiset is not None:
            charge_here = cycle_max_multiset.get(f"Q{charge}", 0) >= 1
            baseline_present = (
                cycle_max_multiset.get("Q1", 0) >= 4
                and cycle_max_multiset.get("Q4", 0) >= 1
            )
        max_count_matches_wall_count = (
            int(inv_summary["max_interface_count"]) == expected_wall_count
        )
        max_multiset_matches_expected = (
            cycle_max_multiset == expected_multiset
        )
        recruited = (
            max_count_matches_wall_count
            and max_multiset_matches_expected
            and vocabulary_preserved
            and charge_here
            and baseline_present
            and int(inv_summary["max_interface_count"]) > base_free_count
        )
        free_count = int(inv_summary["max_interface_count"])
        cycle_record = {
            "kind": "cycle",
            "transient": tau,
            "period": period,
            "canonical_shift": cyc.get("canonical_shift"),
            "canonical_classes_in_cycle": cyc.get("canonical_classes_in_cycle"),
            "seed_row_sha256": core.sha256_text(core.int_to_word(row, n)),
        }
        obstruction = None if recruited else (
            "cycle found but recruitment predicate failed "
            f"(max_count={free_count}, expected_walls={expected_wall_count}, "
            f"max_multiset_matches_expected={max_multiset_matches_expected}, "
            f"vocabulary_preserved={vocabulary_preserved}, charge_here={charge_here}, "
            f"baseline_present={baseline_present})"
        )
    else:
        inv_summary = None
        free_count = None
        vocabulary_preserved = False
        charge_here = False
        baseline_present = False
        recruited = False
        cycle_record = {
            "kind": "cap_no_cycle",
            "horizon": horizon,
            "rows_generated": cyc.get("rows_generated"),
            "seed_row_sha256": core.sha256_text(core.int_to_word(row, n)),
            "final_row_sha256": cyc.get("final_row_sha256"),
            "final_popcount": cyc.get("final_popcount"),
        }
        obstruction = (
            f"no exact canonical cycle within declared horizon {horizon} "
            f"(cap_no_cycle); no recruitment evidence"
        )
    return {
        "position": int(pos),
        "length": int(length),
        "charge": int(charge),
        "seed_row_sha256": core.sha256_text(core.int_to_word(row, n)),
        "initial_interface_inventory": {
            "cluster_count": initial_inv["cluster_count"],
            "charges_cyclic": initial_inv["charges_cyclic"],
            "charge_multiset": initial_inv["charge_multiset"],
        },
        "expected_wall_count_from_pair_construction": expected_wall_count,
        "expected_wall_multiset_from_pair_construction": expected_wall_multiset,
        "cycle": cycle_record,
        "cycle_inventory": inv_summary,
        "returns_to_base_target_class": returns_to_base,
        "vocabulary_preserved": vocabulary_preserved,
        "injected_charge_persistent": charge_here,
        "baseline_components_present": baseline_present,
        "recruited": recruited,
        "obstruction": obstruction,
    }


def _parse_multiset_string(text: str) -> Dict[str, int]:
    """Parse ``str(sorted([('Q1', 4), ('Q4', 1)]))`` deterministically."""
    out: Dict[str, int] = {}
    inner = text.strip()
    if inner.startswith("[") and inner.endswith("]"):
        inner = inner[1:-1]
    for part in inner.split("), ("):
        cleaned = part.strip().strip("()")
        if not cleaned:
            continue
        pieces = cleaned.split(", ")
        if len(pieces) == 2:
            out[pieces[0].strip().strip("'\"")] = int(pieces[1])
    return out


def _run_rule54_recruitment(org: Dict[str, object]) -> Dict[str, object]:
    word = constructs.RULE54_BACKGROUND_WORD
    n = constructs.RULE54_RING_N
    window = int(constructs.CAPS["rule54_interface_window"])
    horizon = int(constructs.CAPS["rule54_recruitment_horizon"])
    base_pairs = _rule54_base_pairs()
    base_row = _build_phase_pairs(base_pairs, word, n)
    # Base organization inventory over its certified cycle.
    base_cyc = core.find_canonical_cycle(base_row, 54, n, 300)
    base_rows = base_cyc["rows"]
    base_inv = _cycle_inventory_summary(
        base_rows,
        int(base_cyc["transient"]),
        int(base_cyc["period"]),
        word,
        n,
        window,
    )
    base_free_count = int(base_inv["free_interface_count"])
    base_target_rows = org["target_rows"]
    base_cycle_record = {
        "initial_word_sha256": core.sha256_text(core.int_to_word(base_row, n)),
        "cycle": {
            "kind": base_cyc["kind"],
            "transient": base_cyc.get("transient"),
            "period": base_cyc.get("period"),
            "canonical_shift": base_cyc.get("canonical_shift"),
        },
        "cycle_inventory": base_inv,
    }
    charge_scan = []
    for q in constructs.CAPS["rule54_recruitment_charges"]:
        case = _rule54_recruitment_case(
            base_pairs,
            int(constructs.CAPS["rule54_recruitment_position"]),
            int(constructs.CAPS["rule54_recruitment_length"]),
            int(q),
            horizon,
            window,
            base_target_rows,
            base_free_count,
        )
        charge_scan.append(case)
    pl_scan = []
    for pos in constructs.CAPS["rule54_recruitment_positions"]:
        for length in constructs.CAPS["rule54_recruitment_lengths"]:
            case = _rule54_recruitment_case(
                base_pairs,
                int(pos),
                int(length),
                4,
                horizon,
                window,
                base_target_rows,
                base_free_count,
            )
            pl_scan.append(case)
    # Iterated recruitment: start from q=4 at declared base position.
    first = _rule54_recruitment_case(
        base_pairs,
        280,
        8,
        4,
        horizon,
        window,
        base_target_rows,
        base_free_count,
    )
    # Reconstruct enlarged pair list for a second injection.
    p = len(word)
    pairs7 = _insert_phase_droplet_pairs(base_pairs, 280, 8, 4, n, p)
    first_free_count = (
        int(first["cycle_inventory"]["free_interface_count"])
        if first["cycle_inventory"]
        else base_free_count
    )
    iterated = []
    for pos in constructs.CAPS["rule54_iterated_positions"]:
        case = _rule54_recruitment_case(
            pairs7,
            int(pos),
            8,
            4,
            horizon,
            window,
            base_target_rows,
            first_free_count,
        )
        case["base_stage"] = "recruited_q4_7wall_cycle"
        iterated.append(case)
    # Resource-only negative control: pure background + q=4 droplet.
    background_pairs = [(0, 0)]
    resource_only_row = _build_phase_pairs(
        _insert_phase_droplet_pairs(background_pairs, 280, 8, 4, n, p),
        word,
        n,
    )
    ro_cyc = core.find_canonical_cycle(resource_only_row, 54, n, 1500)
    ro_inv_initial = core.interface_inventory(resource_only_row, word, n, window)
    if ro_cyc["kind"] == "cycle":
        ro_inv = _cycle_inventory_summary(
            ro_cyc["rows"],
            int(ro_cyc["transient"]),
            int(ro_cyc["period"]),
            word,
            n,
            window,
        )
        ro_cycle = {
            "kind": "cycle",
            "transient": ro_cyc["transient"],
            "period": ro_cyc["period"],
            "canonical_shift": ro_cyc.get("canonical_shift"),
        }
    else:
        ro_inv = None
        ro_cycle = {"kind": "cap_no_cycle", "horizon": 1500}
    resource_only = {
        "description": "isolated charge-4 droplet on pure Rule-54 p=8 background",
        "initial_interface_inventory": {
            "cluster_count": ro_inv_initial["cluster_count"],
            "charges_cyclic": ro_inv_initial["charges_cyclic"],
            "charge_multiset": ro_inv_initial["charge_multiset"],
        },
        "cycle": ro_cycle,
        "cycle_inventory": ro_inv,
        "recruited": False,
        "reason": "no original organization components (0 I1 walls); isolated "
        "resource walls do not form the declared 5-interface organization",
    }
    return {
        "base_organization": base_cycle_record,
        "base_free_interface_count": base_free_count,
        "charge_scan": charge_scan,
        "position_length_scan": pl_scan,
        "iterated_recruitment": iterated,
        "resource_only_negative_control": resource_only,
        "recruited_charges": sorted(
            {int(c["charge"]) for c in charge_scan if c["recruited"]}
        ),
        "charge_scan_recruited_count": sum(1 for c in charge_scan if c["recruited"]),
        "position_length_recruited_count": sum(
            1 for c in pl_scan if c["recruited"]
        ),
    }


def _run_car_recruitment(car_ring: Dict[str, object], car_line: Dict[str, object]) -> Dict[str, object]:
    n = int(car_ring["n"])
    base = int(car_ring["initial_row"])
    ring_cases = []
    for token in constructs.CAPS["car_resource_tokens"]:
        pos = int(token["pos"])
        length = int(token["length"])
        mask = ring_mask_interval(pos, length, n)
        row = base | mask
        horizon = 120
        rows = core.ring_rows(row, 184, n, horizon)
        popcounts = sorted({core.popcount(r) for r in rows})
        target_hits = [t for t, r in enumerate(rows) if core.popcount(r) == 1]
        cycle = core.find_exact_cycle(row, 184, n, 500)
        ring_cases.append(
            {
                "pos": pos,
                "length": length,
                "initial_popcount": core.popcount(row),
                "popcount_unique_over_horizon": popcounts,
                "target_class_hit_times": target_hits[:10],
                "target_class_hit_count": len(target_hits),
                "cycle": {
                    k: v
                    for k, v in cycle.items()
                    if k not in ("rows", "cycle_row_sha256")
                },
                "recruited": len(target_hits) > 0 and core.popcount(row) > 1,
                "obstruction": "particle number conserved: popcount stays "
                f"{core.popcount(row)} > 1 for the declared horizon",
            }
        )
    line_cases = []
    for token in constructs.CAPS["car_line_boundary_tokens"]:
        pos = int(token["pos"])
        row = int(car_line["initial_row"]) ^ (1 << pos)
        res = run_case(
            car_line, _flip_op([pos]), 0, int(constructs.CAPS["car_line_horizon"])
        )
        line_cases.append(
            _compact_case(
                res,
                {
                    "pos": pos,
                    "target_class_restored": res["restored"],
                    "recruited": False,
                    "reason": "exogenous token exits the declared open boundary; "
                    "no net component production/incorporation into the single "
                    "car organization",
                },
            )
        )
    return {
        "ring_base": {
            "rule": 184,
            "n": n,
            "initial_popcount": 1,
            "target_class": "single particle (popcount 1)",
        },
        "ring_token_cases": ring_cases,
        "ring_recruited_count": sum(1 for c in ring_cases if c["recruited"]),
        "ring_target_class_restored_count": sum(
            1 for c in ring_cases if c["target_class_hit_count"] > 0
        ),
        "line_boundary_cases": line_cases,
        "line_boundary_recruited_count": 0,
    }


def _run_glider_recruitment(glider: Dict[str, object]) -> Dict[str, object]:
    h = int(constructs.CAPS["glider_perturbation_horizon"])
    cases = []
    for tok in constructs.CAPS["glider_resource_tokens"]:
        pos = int(tok["pos"])
        length = int(tok["length"])
        t_start = int(tok["time"])
        cells = list(range(pos, pos + length))
        res = run_case(glider, _flip_op(cells), t_start, h)
        boundary_touched = bool(res.get("window_boundary_touched", False))
        recruited = bool(res["restored"]) and not boundary_touched
        cases.append(
            _compact_case(
                res,
                {
                    "pos": pos,
                    "length": length,
                    "time": t_start,
                    "cells": cells,
                    "recruited_uptake_with_maintenance": recruited,
                    "reason": (
                        "token absorption returned the trajectory to the declared "
                        "glider target class without window-boundary loss"
                        if recruited
                        else (
                            "defect support touched declared open-window boundary; "
                            "boundary absorption, not interior uptake"
                            if boundary_touched
                            else "trajectory did not return to declared glider "
                            "target class within horizon"
                        )
                    ),
                },
            )
        )
    return {
        "cases": cases,
        "case_count": len(cases),
        "recruited_count": sum(
            1 for c in cases if c["recruited_uptake_with_maintenance"]
        ),
        "declared_resource_family": "single-bit (and timed) flip tokens at "
        "declared open-window cells",
    }


def _run_interface_pair_recruitment(ip: Dict[str, object]) -> Dict[str, object]:
    h = int(constructs.CAPS["interface_pair_horizon"])
    cases = []
    for cell in constructs.CAPS["interface_pair_recruitment_cells"]:
        res = run_case(ip, _flip_op([int(cell)]), 0, h)
        recruited = bool(res["restored"])
        cases.append(
            _compact_case(
                res,
                {
                    "cell": int(cell),
                    "recruited_uptake_with_maintenance": recruited,
                    "reason": (
                        "token injection returned the trajectory to the declared "
                        "two-domain class"
                        if recruited
                        else "token injection did not return the trajectory to "
                        "the declared two-domain class within horizon"
                    ),
                },
            )
        )
    return {
        "cases": cases,
        "case_count": len(cases),
        "recruited_count": sum(
            1 for c in cases if c["recruited_uptake_with_maintenance"]
        ),
        "declared_resource_family": "single-bit flip tokens at cut/interior/"
        "background cells of the ring-1120 two-domain pair",
    }


def run_recruitment_section(specs: Dict[str, Dict[str, object]]) -> Dict[str, object]:
    org = specs["r54_interface_org_ring"]
    rule54 = _run_rule54_recruitment(org)
    car = _run_car_recruitment(specs["r184_car_ring"], specs["r184_car_line"])
    glider = _run_glider_recruitment(specs["r110_glider_line"])
    interface_pair = _run_interface_pair_recruitment(
        specs["r110_interface_pair_ring"]
    )
    # Rule 0 / 255 vacuity recruitment negative controls.
    vacuity_rows = []
    for rule, bit in ((0, 0), (255, 1)):
        n = 16
        target = ((1 << n) - 1) if bit else 0
        bg_row = target
        injected = bg_row ^ ((1 << 3) | (1 << 7) | (1 << 11))
        after = core.ring_step(injected, rule, n)
        vacuity_rows.append(
            {
                "rule": rule,
                "n": n,
                "injected_row_sha256": core.sha256_text(
                    core.int_to_word(injected, n)
                ),
                "row_after_one_step_sha256": core.sha256_text(
                    core.int_to_word(after, n)
                ),
                "absorbed_to_uniform_in_one_step": after == target,
                "organization_present": False,
                "recruited": False,
                "reason": "rule maps every row to the trivial uniform row in "
                "one step; no organization components exist",
            }
        )
    # Rule-90 additive resource negative control.
    n90 = 48
    row0 = 1 << (n90 // 2)
    rows90 = core.ring_rows(row0, 90, n90, 12)
    spans90 = [
        core.support_summary(
            rows90[t] ^ core.background_row("0", 0, t, n90, 0), n90
        )["span"]
        for t in range(13)
    ]
    rule90_control = {
        "rule": 90,
        "n": n90,
        "horizon": 12,
        "spans": spans90,
        "spans_equal_2t_plus_1_until_ring_wrap": all(
            spans90[t] == 2 * t + 1 for t in range(0, 12)
        ),
        "recruited": False,
        "reason": "additive spreading ball; no persistent organization component",
    }
    return {
        "r54_interface_org_ring": rule54,
        "r184_car_ring_and_line": car,
        "r110_glider_line": glider,
        "r110_interface_pair_ring": interface_pair,
        "rule0_rule255_vacuity": {
            "injection_cases": vacuity_rows,
            "recruited_count": 0,
        },
        "rule90_resource_only": rule90_control,
    }


# ---------------------------------------------------------------------------
# Panel negative/positive control probes and exact lemmas
# ---------------------------------------------------------------------------


def _control_background_spec(rule: int) -> Dict[str, object]:
    cert = constructs.background_spec(rule)
    p = int(cert["p"])
    n = p * ((int(constructs.CAPS["panel_control_ring_min_n"]) + p - 1) // p)
    return {
        "name": f"control_rule_{rule}",
        "rule": rule,
        "geometry": "ring",
        "background": cert,
        "phi": 0,
        "t0": 0,
        "n": n,
        "reference_horizon": int(constructs.CAPS["panel_control_horizon"]),
        "initial_row": core.background_row(
            str(cert["word"]), int(cert["s"]), 0, n, 0
        ),
        "mode_width_cap": int(constructs.CAPS["panel_control_mode_width_cap"]),
    }



def _circular_span(positions: Sequence[int], n: int) -> int:
    if not positions:
        return 0
    if len(positions) >= n:
        return n
    gaps = []
    k = len(positions)
    for i in range(k):
        a = positions[i]
        b = positions[(i + 1) % k]
        gap = (b - a) % n
        if gap == 0:
            gap = n
        gaps.append(gap)
    return n - max(gaps) + 1


def _classify_control_probe(
    cspec: Dict[str, object], row0: int, horizon: int
) -> Dict[str, object]:
    rule = int(cspec["rule"])
    n = int(cspec["n"])
    bg = cspec["background"]
    word = str(bg["word"])
    s = int(bg["s"])
    rows = core.ring_rows(row0, rule, n, horizon)
    absorbed = None
    max_linear_span = 0
    max_circular_span = 0
    max_count = 0
    for t in range(horizon + 1):
        B = core.background_row(word, s, t, n, 0)
        D = rows[t] ^ B
        if t >= 1 and D == 0 and absorbed is None:
            absorbed = t
        summ = core.support_summary(D, n)
        pos = summ["positions"]
        cspan = _circular_span(pos, n) if pos else 0
        if summ["span"] > max_linear_span:
            max_linear_span = summ["span"]
        if cspan > max_circular_span:
            max_circular_span = cspan
        if summ["count"] > max_count:
            max_count = summ["count"]
    final_B = core.background_row(word, s, horizon, n, 0)
    final_D = rows[horizon] ^ final_B
    cyc = core.find_exact_cycle(row0, rule, n, horizon)
    cap = int(cspec["mode_width_cap"])
    if absorbed is not None:
        outcome = "absorbed_to_background"
    elif max_count <= cap and max_circular_span <= cap:
        outcome = "bounded_persistent_defect"
    else:
        outcome = "spreading_defect"
    final_sum = core.support_summary(final_D, n)
    return {
        "outcome": outcome,
        "absorbed_time": absorbed,
        "max_defect_count": max_count,
        "max_defect_span": max_linear_span,
        "max_circular_span": max_circular_span,
        "final_defect_count": final_sum["count"],
        "final_defect_span": final_sum["span"],
        "cycle": {
            k: v
            for k, v in cyc.items()
            if k not in ("rows", "cycle_row_sha256")
        },
        "final_row_sha256": core.sha256_text(core.int_to_word(rows[-1], n)),
    }


def run_panel_controls() -> Dict[str, object]:
    horizon = int(constructs.CAPS["panel_control_horizon"])
    out: Dict[str, object] = {}
    for rule in core.CONTROL_RULES:
        cspec = _control_background_spec(rule)
        n = int(cspec["n"])
        bg_word = str(cspec["background"]["word"])
        bg_row = int(cspec["initial_row"])
        probes = [
            ("flip_cell_0", _flip_op([0])),
            ("flip_cell_center", _flip_op([n // 2])),
            ("flip_two_cells_0_1", _flip_op([0, 1])),
            ("flip_region_center_len3", _flip_region_op(n // 2, 3)),
        ]
        details = []
        for label, op in probes:
            row0 = apply_world_op(cspec, bg_row, 0, op)
            res = _classify_control_probe(cspec, row0, horizon)
            details.append(
                dict(
                    {
                        "label": label,
                        "op": op,
                        "initial_row_sha256": core.sha256_text(
                            core.int_to_word(row0, n)
                        ),
                        "background_only": op.get("op") == "erase_region_to_background",
                    },
                    **res,
                )
            )
        out[str(rule)] = {
            "rule": rule,
            "background": cspec["background"],
            "ring_n": n,
            "horizon": horizon,
            "mode_width_cap": cspec["mode_width_cap"],
            "declared_organization_construct": False,
            "probes": details,
            "outcome_counts": _counts(details, "outcome"),
        }
    return out


def run_control_lemmas(specs: Dict[str, Dict[str, object]]) -> Dict[str, object]:
    checks: List[Dict[str, object]] = []

    def add(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": bool(ok), "detail": detail})

    # Local truth-table exact identities.
    for rule, fn in (
        (0, lambda l, c, h: 0),
        (255, lambda l, c, h: 1),
        (90, lambda l, c, h: l ^ h),
        (170, lambda l, c, h: h),
        (204, lambda l, c, h: c),
        (184, lambda l, c, h: (l & (1 - c)) | (c & h)),
    ):
        ok = all(
            core.rule_bit(rule, l, c, h) == fn(l, c, h)
            for l in (0, 1)
            for c in (0, 1)
            for h in (0, 1)
        )
        add(f"local_truth_table_rule_{rule}", ok, "all 8 local triples")

    # Rule 0 / 255 exhaustive one-step absorption widths 1..6.
    wmax = int(constructs.CAPS["neg_control_exhaustive_width_max"])
    absorb_checks = 0
    absorb_fail = 0
    for rule, bit in ((0, 0), (255, 1)):
        for n in range(1, wmax + 1):
            target = ((1 << n) - 1) if bit else 0
            for x in range(1 << n):
                absorb_checks += 1
                if core.ring_step(x, rule, n) != target:
                    absorb_fail += 1
    add(
        "rule0_rule255_exhaustive_one_step_absorption",
        absorb_fail == 0,
        f"{absorb_checks} checks, {absorb_fail} failures, widths 1..{wmax}",
    )

    # Ring identities / exhaustiveness widths 1..8.
    ident_checks = 0
    ident_fail = 0
    for n in range(1, 9):
        mask = (1 << n) - 1
        for x in range(1 << n):
            pairs = [
                (170, core.shift_int(x, -1, n)),
                (204, x),
                (90, core.shift_int(x, 1, n) ^ core.shift_int(x, -1, n)),
            ]
            for rule, want in pairs:
                ident_checks += 1
                if core.ring_step(x, rule, n) != want:
                    ident_fail += 1
            ident_checks += 1
            if core.popcount(core.ring_step(x, 184, n)) != core.popcount(x):
                ident_fail += 1
    add(
        "ring_identities_170_204_90_184_bitcount",
        ident_fail == 0,
        f"{ident_checks} checks, {ident_fail} failures, rings 1..8",
    )

    # Rule-90 Lucas line counts.
    w90 = 90
    seed90 = 45
    row = 1 << seed90
    rows90 = [row]
    for _ in range(20):
        rows90.append(core.line_step(rows90[-1], 90, w90, 0, 0))
    lucas_ok = True
    lucas_counts = []
    for t, r in enumerate(rows90):
        cnt = core.popcount(r)
        lucas_counts.append(cnt)
        if cnt != 1 << core.popcount(t):
            lucas_ok = False
    add(
        "rule90_lucas_2_popcount_t",
        lucas_ok,
        f"{len(rows90)} time checks, counts first6={lucas_counts[:6]}",
    )

    # Rule-30 spreading spans 2t+1.
    w30 = 160
    row30 = 1 << 60
    rows30 = [row30]
    for _ in range(30):
        rows30.append(core.line_step(rows30[-1], 30, w30, 0, 0))
    spans30 = [
        core.support_summary(r, w30)["span"] - (1 if r else 0)
        for r in rows30
    ]
    # support_summary span of single seed is 1 = 2*0+1; keep direct spans
    spans30 = [core.support_summary(r, w30)["span"] for r in rows30]
    spans_ok = all(spans30[t] == 2 * t + 1 for t in range(31))
    add(
        "rule30_spans_2t_plus_1",
        spans_ok,
        f"31 time checks, max_span={max(spans30)}",
    )

    # Reference trajectories satisfy declared target classes (already asserted
    # in build_constructs; recount explicitly).
    ref_checks = 0
    ref_fail = 0
    for name, spec in specs.items():
        for t, row in enumerate(spec["reference_rows"]):
            ref_checks += 1
            if spec["geometry"] == "line":
                ok = constructs.line_target_class(spec, int(row), t, int(row))
            else:
                ok = constructs.ring_target_class(spec, int(row), t, int(row))
            if not ok:
                ref_fail += 1
    add(
        "unperturbed_reference_in_target_class",
        ref_fail == 0,
        f"{ref_checks} reference rows",
    )

    # Empty perturbation is not counted as repair/restoration.
    empty_ok = True
    for name, spec in specs.items():
        horizon = int(spec["reference_horizon"])
        res = run_case(spec, _flip_op([]), 0, horizon)
        if res["outcome"] != "identical_no_effect" or res["restored"]:
            empty_ok = False
    add("empty_perturbation_not_counted", empty_ok, f"{len(specs)} constructs")

    # Rule-54 recurrence and target-row membership checks.
    org = specs["r54_interface_org_ring"]
    add(
        "rule54_recurrence_250_shift238",
        int(org["recurrence"]["failures"]) == 0
        and int(org["recurrence"]["checks"]) == int(
            constructs.CAPS["rule54_recurrence_checks"]
        ),
        f"{org['recurrence']['checks']} checks",
    )
    membership_checks = 0
    membership_fail = 0
    for t, row in enumerate(org["reference_rows"]):
        membership_checks += 1
        if int(row) not in org["target_rows"]:
            membership_fail += 1
    add(
        "rule54_reference_rows_in_target_set",
        membership_fail == 0,
        f"{membership_checks} rows, {membership_fail} failures",
    )
    # Glider ring exact cycle period 3*301.
    glider_ring = specs["r110_glider_ring"]
    cyc = core.find_exact_cycle(
        int(glider_ring["initial_row"]), 110, int(glider_ring["n"]), 1000
    )
    add(
        "glider_ring_exact_cycle_903",
        cyc["kind"] == "cycle" and cyc.get("period") == 903,
        f"kind={cyc['kind']} period={cyc.get('period')}",
    )

    # Car ring particle-number conservation across the full single-cell scan.
    car_ring = specs["r184_car_ring"]
    n = int(car_ring["n"])
    h = int(constructs.CAPS["car_ring_horizon"])
    cons_checks = 0
    cons_fail = 0
    for cell in range(n):
        row = int(car_ring["initial_row"]) ^ (1 << cell)
        pc0 = core.popcount(row)
        cur = row
        cons_checks += 1
        if core.popcount(cur) != pc0:
            cons_fail += 1
        for _ in range(h):
            cur = core.ring_step(cur, 184, n)
            cons_checks += 1
            if core.popcount(cur) != pc0:
                cons_fail += 1
    add(
        "car_ring_popcount_conserved_full_scan",
        cons_fail == 0,
        f"{cons_checks} step-checks, {cons_fail} failures",
    )

    passed = sum(1 for c in checks if c["passed"])
    return {
        "checks": checks,
        "checks_total": len(checks),
        "checks_failures": len(checks) - passed,
    }
