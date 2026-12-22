"""Named exact experiments for the Round-11 intrinsic-boundaries lane.

Every experiment returns plain JSON-serializable data (integers, strings,
rationals as strings, booleans).  No floating point is used anywhere.

Presentations (declared initial conditions; the background is *discovered*
from the rule, never hardcoded):

======================  ====  =========  ====  ===========================================
id                      rule  ring N     T     initial row
======================  ====  =========  ====  ===========================================
``r110_glider_a``       110   280        30    ether tiled, block ``0111`` at cell 152
``r110_stationary``     110   280        30    ether tiled, block ``101000`` at cell 148
``r54_glider``           54    88        20    ether ``0001`` tiled, cells 1,2 set to 1
``r184_car``            184    24        12    single ``1`` at cell 0
``r30_spread``           30    84        24    single ``1`` at cell 42
======================  ====  =========  ====  ===========================================
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

from . import core as C
from . import criteria as K

CAPS = {
    "background_p_max": 14,
    "background_l_max": 14,
    "c1_width_cap": 16,
    "c1_q_cap": 8,
    "c1_d_cap": 4,
    "c1_min_checks": 2,
    "c2_depths": [0, 1, 2],
    "c2_max_past_width_for_full_quotient": 9,
    "c3_gamma_grid": ["0", "1/2", "1", "3/2", "2", "3"],
    "c3_beta_grid": ["0", "1"],
    "c3_max_machine_entries": 262144,
    "c3_width_cap": 8,
    "c3_readouts": ["word", "edge", "leading", "trailing"],
    "static_n": 5,
    "static_horizon": 3,
    "static_betas": ["0", "1/2", "1"],
}


def sha256_json(obj) -> str:
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(blob).hexdigest()


# ---------------------------------------------------------------------------
# Presentation preparation
# ---------------------------------------------------------------------------


def prepare_presentation(
    preset: Dict, orbit_cache: Dict[int, List[Dict]]
) -> Dict:
    """Build a presentation, discover its background and return all traces."""
    rule = preset["rule"]
    n = preset["n"]
    horizon = preset["horizon"]
    if rule not in orbit_cache:
        orbit_cache[rule] = C.enumerate_background_orbits(
            rule, CAPS["background_p_max"], CAPS["background_l_max"]
        )
    orbits = orbit_cache[rule]
    rows = C.trajectory(rule, preset["x0"], n, horizon)
    selection = C.background_selection_table(orbits, n, rows, horizon)
    best = selection["best"]
    orbit = [
        o
        for o in orbits
        if o["p"] == best["p"] and o["base_word"] == best["base_word"]
    ][0]
    bg = C.background_rows(
        orbit, n, horizon, best["ring_shift"], best["temporal_phase"]
    )
    defects = C.defect_masks(rows, bg)
    return {
        "preset": preset,
        "orbits": orbits,
        "orbit": orbit,
        "rows": rows,
        "bg": bg,
        "defects": defects,
        "selection": selection,
        "best": best,
    }


def default_presets() -> List[Dict]:
    """The five declared presentations of this lane."""
    ether = "00010011011111"
    n110 = 280
    x110 = C.tile_background(ether, n110)

    def replace_block(base: int, pos: int, word: str) -> int:
        mask = ((1 << len(word)) - 1) << pos
        return (base & ~mask) | (C.word_to_int(word) << pos)

    x54 = C.tile_background("0001", 88) | (1 << 1) | (1 << 2)
    return [
        {
            "id": "r110_glider_a",
            "rule": 110,
            "n": n110,
            "horizon": 30,
            "x0": replace_block(x110, 152, "0111"),
            "construction": "ether tiled on a 280-ring; block 0111 replacing cells 152..155",
        },
        {
            "id": "r110_stationary",
            "rule": 110,
            "n": n110,
            "horizon": 30,
            "x0": replace_block(x110, 148, "101000"),
            "construction": "ether tiled on a 280-ring; block 101000 replacing cells 148..153",
        },
        {
            "id": "r54_glider",
            "rule": 54,
            "n": 88,
            "horizon": 20,
            "x0": x54,
            "construction": "ether 0001 tiled on an 88-ring; cells 1 and 2 set to 1",
        },
        {
            "id": "r184_car",
            "rule": 184,
            "n": 24,
            "horizon": 12,
            "x0": 1,
            "construction": "single 1 at cell 0 on a 24-ring",
        },
        {
            "id": "r30_spread",
            "rule": 30,
            "n": 84,
            "horizon": 24,
            "x0": 1 << 42,
            "construction": "single 1 at cell 42 on an 84-ring",
        },
    ]


# ---------------------------------------------------------------------------
# E1 - background family from the rule alone
# ---------------------------------------------------------------------------


def e1_background_family(orbit_cache: Dict[int, List[Dict]]) -> Dict:
    rules = [110, 54, 184, 30]
    out: Dict = {}
    for rule in rules:
        orbits = C.enumerate_background_orbits(
            rule, CAPS["background_p_max"], CAPS["background_l_max"]
        )
        orbit_cache[rule] = orbits
        by_p: Dict[str, int] = {}
        for o in orbits:
            by_p[str(o["p"])] = by_p.get(str(o["p"]), 0) + 1
        shift_orbits = [o for o in orbits if o["is_shift_orbit"]]
        entry = {
            "rule": rule,
            "caps": {
                "p_max": CAPS["background_p_max"],
                "l_max": CAPS["background_l_max"],
            },
            "n_orbits": len(orbits),
            "n_shift_orbits": len(shift_orbits),
            "n_orbits_by_p": by_p,
            "orbits_sha256": sha256_json(
                [
                    [o["p"], o["L"], o["shift_s"], o["word_cycle"]]
                    for o in orbits
                ]
            ),
        }
        if len(orbits) <= 40:
            entry["orbits"] = [
                {
                    "p": o["p"],
                    "L": o["L"],
                    "shift_s": o["shift_s"],
                    "base_word": o["base_word"],
                    "word_cycle": o["word_cycle"],
                }
                for o in orbits
            ]
        else:
            entry["orbits_note"] = (
                "orbit list omitted (n_orbits > 40); see orbits_sha256"
            )
        out[str(rule)] = entry
    return out


# ---------------------------------------------------------------------------
# E2 - C1 symmetry-defect criterion on every presentation
# ---------------------------------------------------------------------------


def c1_for_presentation(prep: Dict) -> Dict:
    preset = prep["preset"]
    n = preset["n"]
    horizon = preset["horizon"]
    defects = prep["defects"]
    report = K.symmetry_defect_report(
        defects,
        n,
        horizon,
        CAPS["c1_width_cap"],
        CAPS["c1_q_cap"],
        CAPS["c1_d_cap"],
        min_checks=CAPS["c1_min_checks"],
    )
    # keep components compact but complete
    comps = []
    for comp in report["components"]:
        comps.append(
            {
                "t_range": comp["t_range"],
                "n_times": comp["n_times"],
                "total_cells": comp["total_cells"],
                "max_hull_width": comp["max_hull_width"],
                "localized": comp["localized"],
                "rigid": comp["rigid"],
                "velocity_lab": comp["velocity_lab"],
                "hull_tie_times": comp["hull_tie_times"],
                "hull_widths": comp["hull_widths"],
                "sites_by_time_sha256": sha256_json(comp["sites_by_time"]),
                "phase_aligned": comp.get("phase_aligned"),
            }
        )
    orbit = prep["orbit"]
    # lab-frame versus ether-frame velocity of every rigidly moving component
    for comp, comp_in in zip(comps, report["components"]):
        rigid = comp["rigid"]
        if rigid is not None:
            q = rigid["q"]
            d = rigid["d"]
            p = orbit["p"]
            s = orbit["shift_s"] if orbit["shift_s"] is not None else 0
            comp["frame_velocities"] = {
                "lab_block_q": q,
                "lab_displacement_d": d,
                "lab_velocity": f"{d}/{q}",
                "background_p": p,
                "background_shift_s": orbit["shift_s"],
                "background_temporal_period_L": orbit["L"],
                "ether_frame_residue_mod_p": (d - s * q) % p,
                "phase_locked": (d - s * q) % p == 0,
            }
    return {
        "n_components": report["n_components"],
        "defect_sizes_by_time": report["defect_sizes_by_time"],
        "components": comps,
    }


# ---------------------------------------------------------------------------
# E3 - C2 causal-state / domain-partition criterion
# ---------------------------------------------------------------------------


def c2_for_presentation(prep: Dict) -> Dict:
    preset = prep["preset"]
    rule = preset["rule"]
    n = preset["n"]
    horizon = preset["horizon"]
    rows = prep["rows"]
    bg = prep["bg"]
    out: Dict = {}
    for k in CAPS["c2_depths"]:
        rep = K.causal_state_report(rule, rows, n, horizon, k, bg)
        br = rep["background_relative"]
        out[str(k)] = {
            "valid_times": rep["valid_times"],
            "wall_count_by_time": rep["wall_count_by_time"],
            "domain_count_by_time": rep["domain_count_by_time"],
            "total_walls": rep["total_walls"],
            "walls_sha256": sha256_json(rep["walls_by_time"]),
            "quotient": rep.get("quotient"),
            "background_relative": {
                "cs_defect_count_by_time": br["cs_defect_count_by_time"],
                "residual_wall_count_by_time": br["residual_wall_count_by_time"],
                "background_plain_wall_count_by_time": br[
                    "background_plain_wall_count_by_time"
                ],
                "dilation_identity_mismatches": br[
                    "dilation_identity_mismatches"
                ],
                "residual_boundary_identity_mismatches": br[
                    "residual_boundary_identity_mismatches"
                ],
                "cs_defect_sha256": sha256_json(br["cs_defect_by_time"]),
                "residual_walls_sha256": sha256_json(br["residual_walls_by_time"]),
            },
        }
    return out


# ---------------------------------------------------------------------------
# E4 - C3 declared objective over moving frames
# ---------------------------------------------------------------------------


def compress_candidates(cands: Sequence[Dict]) -> List[Dict]:
    """Unique (q, d, width, readout, leak, profile) rows with anchor sets."""
    rows: Dict[Tuple, Dict] = {}
    for c in cands:
        p = c["profile"]
        key = (
            c["q"],
            c["d"],
            c["width"],
            c["readout"],
            c["max_leak"],
            p["state_bits"],
            p["input_bits_per_step"],
            p["output_bits_per_step"],
            p["transition_entries"],
            p["program_bits"],
            p["clock_bits"],
        )
        rows.setdefault(key, {"anchors": []})["anchors"].append(c["anchor"])
    out = []
    for key in sorted(rows):
        out.append(
            {
                "q": key[0],
                "d": key[1],
                "width": key[2],
                "readout": key[3],
                "max_leak": key[4],
                "state_bits": key[5],
                "input_bits_per_step": key[6],
                "output_bits_per_step": key[7],
                "transition_entries": key[8],
                "program_bits": key[9],
                "clock_bits": key[10],
                "anchors": sorted(rows[key]["anchors"]),
            }
        )
    return out


def c3_objective_for_presentation(
    prep: Dict,
    frames: Sequence[Tuple[int, int]],
    widths: Sequence[int],
    anchors: Sequence[int],
    readouts: Sequence[str],
) -> Dict:
    preset = prep["preset"]
    rule = preset["rule"]
    n = preset["n"]
    horizon = preset["horizon"]
    defects = prep["defects"]
    max_w = CAPS["c3_width_cap"]
    usable: List[Tuple[int, int, int, str]] = []
    skipped: List[Dict] = []
    machines: Dict[Tuple[int, int, int, str], Dict] = {}
    for q, d in frames:
        for w in widths:
            if w > max_w:
                continue
            entries = (1 << w) * (1 << (2 * q))
            if entries > CAPS["c3_max_machine_entries"]:
                skipped.append({"q": q, "d": d, "width": w, "reason": "entries cap"})
                continue
            for ro in readouts:
                usable.append((q, d, w, ro))
                machines[(q, d, w, ro)] = C.block_frame_transducer(
                    rule, w, q, d, ro
                )
    cands: List[Dict] = []
    for q, d, w, ro in usable:
        machine = machines[(q, d, w, ro)]
        prof = machine["profile"]
        for anchor in anchors:
            leak = K.frame_leak(defects, n, horizon, q, d, anchor, w)
            cands.append(
                {
                    "width": w,
                    "q": q,
                    "d": d,
                    "anchor": anchor,
                    "readout": ro,
                    "profile": prof,
                    "max_leak": leak,
                }
            )
    minimizers: Dict = {}
    for beta_s in CAPS["c3_beta_grid"]:
        for gamma_s in CAPS["c3_gamma_grid"]:
            beta = Fraction(beta_s)
            gamma = Fraction(gamma_s)
            mm = K.objective_minimizers(cands, gamma, beta)
            minimizers[f"beta={beta_s},gamma={gamma_s}"] = {
                "best_value": mm["best_value"],
                "n_minimizers": mm["n_minimizers"],
                "minimizers": [
                    {
                        "q": c["q"],
                        "d": c["d"],
                        "width": c["width"],
                        "anchor": c["anchor"],
                        "readout": c["readout"],
                        "max_leak": c["max_leak"],
                        "state_bits": c["profile"]["state_bits"],
                        "input_bits_per_step": c["profile"][
                            "input_bits_per_step"
                        ],
                    }
                    for c in mm["minimizers"]
                ],
            }
    # exact gamma breakpoints at beta = 0
    breakpoints = K.objective_weight_regions(cands)["breakpoints_gamma"]
    word_cands = [c for c in cands if c["readout"] == "word"]
    word_flat = [
        {
            "q": c["q"],
            "d": c["d"],
            "width": c["width"],
            "anchor": c["anchor"],
            "state_bits": c["profile"]["state_bits"],
            "max_leak": c["max_leak"],
        }
        for c in word_cands
    ]
    pareto_word = K.pareto_minimal(word_flat, ["state_bits", "max_leak"])
    return {
        "frames": [[q, d] for q, d in frames],
        "widths": list(widths),
        "anchors": list(anchors),
        "readouts": list(readouts),
        "n_candidates": len(cands),
        "n_machines": len(usable),
        "skipped": skipped,
        "candidate_rows": compress_candidates(cands),
        "minimizers_by_weight": minimizers,
        "gamma_breakpoints_beta0": breakpoints[:24],
        "n_gamma_breakpoints_beta0": len(breakpoints),
        "pareto_word_readout": [word_flat[i] for i in pareto_word],
    }


# ---------------------------------------------------------------------------
# E5 - C3 static (subsystem) partition objective
# ---------------------------------------------------------------------------


def e5_static_partitions() -> Dict:
    betas = [Fraction(s) for s in CAPS["static_betas"]]
    out: Dict = {}
    for rule in (110, 54, 184, 30):
        rep = K.static_partition_objective(
            rule, CAPS["static_n"], CAPS["static_horizon"], betas
        )
        rep["profiles_sha256"] = sha256_json(rep["profiles"])
        rep["profiles"] = [
            p for p in rep["profiles"] if len(p["blocks"]) <= 2
        ]
        rep["profiles_note"] = (
            "profiles with <= 2 blocks listed; all 16 included in profiles_sha256"
        )
        out[str(rule)] = rep
    return out


# ---------------------------------------------------------------------------
# E6 - gauge symmetries of the declared cost profile
# ---------------------------------------------------------------------------


def e6_gauge() -> Dict:
    # (a) translation gauge: shifting the presentation and the frame anchor
    # jointly leaves the defect pattern and the transducer profile unchanged
    ether = "00010011011111"
    n = 280
    horizon = 12
    base = C.tile_background(ether, n)
    x0 = base
    mask = ((1 << 4) - 1) << 152
    x0 = (x0 & ~mask) | (C.word_to_int("0111") << 152)
    shifts = [0, 3, 7, 14, 28]
    rows0 = C.trajectory(110, x0, n, horizon)
    orb = [
        o
        for o in C.enumerate_background_orbits(110, 14, 14)
        if C.canonical_rotation(o["base_word"]) == ether
    ][0]
    bg0 = C.background_rows(orb, n, horizon, 1, 0)
    d0 = C.defect_masks(rows0, bg0)
    trans_rows = []
    for s in shifts:
        xs = C.shift_int(x0, s, n)
        bgs = C.background_rows(orb, n, horizon, (1 + s) % 14, 0)
        rows_s = C.trajectory(110, xs, n, horizon)
        d_s = C.defect_masks(rows_s, bgs)
        # defect supports are exactly the shifted supports
        same = all(
            C.shift_int(d0[t], s, n) == d_s[t] for t in range(horizon + 1)
        )
        hull0 = [C.circular_hull(C.bit_positions(d0[t], n), n)["hull_width"] for t in range(horizon + 1)]
        hull_s = [C.circular_hull(C.bit_positions(d_s[t], n), n)["hull_width"] for t in range(horizon + 1)]
        prof = C.block_frame_transducer(110, 4, 3, 2, "word")["profile"]
        trans_rows.append(
            {
                "shift": s,
                "defect_supports_are_shifted": same,
                "hull_widths_equal": hull0 == hull_s,
                "profile_sha256": sha256_json(prof),
            }
        )
    # (b) background-phase gauge: all minimal-max-defect phases of the ether
    rows = C.trajectory(110, x0, n, 30)
    orbits = C.enumerate_background_orbits(110, 14, 14)
    sel = C.background_selection_table(orbits, n, rows, 30)
    best = sel["best"]
    phase_rows = []
    for r in range(14):
        for t0 in range(7):
            bg = C.background_rows(orb, n, 30, r, t0)
            sizes = [(rows[t] ^ bg[t]).bit_count() for t in range(31)]
            if max(sizes) == best["max_defect"]:
                dm = C.defect_masks(rows, bg)
                hulls = [
                    C.circular_hull(C.bit_positions(dm[t], n), n)["hull_width"]
                    for t in range(31)
                ]
                phase_rows.append(
                    {
                        "ring_shift": r,
                        "temporal_phase": t0,
                        "max_defect": best["max_defect"],
                        "defect_sizes": sizes,
                        "hull_widths": hulls,
                    }
                )
    # (c) frame clock gauge: same velocity, coarser block time
    clock_rows = []
    for (q, d) in [(3, 2), (6, 4)]:
        for w in (2, 3):
            prof = C.block_frame_transducer(110, w, q, d, "word")["profile"]
            clock_rows.append({"q": q, "d": d, "width": w, "profile": prof})
    # (d) reflection gauge: profile invariance under d -> -d
    reflect_rows = []
    for ro in ("word", "edge", "leading", "trailing"):
        for rule in (90, 184, 54, 110):
            a = C.block_frame_transducer(rule, 2, 1, 1, ro)["profile"]
            b = C.block_frame_transducer(rule, 2, 1, -1, ro)["profile"]
            reflect_rows.append(
                {
                    "rule": rule,
                    "readout": ro,
                    "width": 2,
                    "q": 1,
                    "profiles_equal": a == b,
                    "q_forward": a["q_states"],
                    "q_reverse": b["q_states"],
                }
            )
    return {
        "translation": trans_rows,
        "background_phase": {
            "max_defect": best["max_defect"],
            "n_minimal_phases": len(phase_rows),
            "phases": phase_rows[:12],
            "hull_width_sequences_cyclically_permuted": _cyclic_permutations(
                [p["hull_widths"] for p in phase_rows]
            ),
        },
        "clock": clock_rows,
        "reflection": reflect_rows,
    }


def _cyclic_permutations(seqs: Sequence[Sequence[int]]) -> bool:
    """True iff every sequence is a cyclic rotation of the first one."""
    if not seqs:
        return True
    base = list(seqs[0])
    m = len(base)
    rots = {tuple(base[i:] + base[:i]) for i in range(m)}
    return all(tuple(s) in rots for s in seqs)


# ---------------------------------------------------------------------------
# E7 - identifiability witnesses
# ---------------------------------------------------------------------------


def e7_identifiability(
    preps: Dict[str, Dict], orbit_cache: Dict[int, List[Dict]]
) -> Dict:
    out: Dict = {}

    # W1: window width / anchor ambiguity (Rule 184 single car)
    prep = preps["r184_car"]
    rows = prep["rows"]
    defects = prep["defects"]
    n = prep["preset"]["n"]
    horizon = prep["preset"]["horizon"]
    w_rows = []
    for w in (1, 2, 3, 4):
        for a in (-1, 0, 1):
            prof = C.block_frame_transducer(184, w, 1, 1, "word")["profile"]
            leak = K.frame_leak(defects, n, horizon, 1, 1, a, w)
            w_rows.append(
                {
                    "width": w,
                    "anchor": a,
                    "max_leak": leak,
                    "q_states": prof["q_states"],
                    "state_bits": prof["state_bits"],
                    "transition_entries": prof["transition_entries"],
                    "program_bits": prof["program_bits"],
                }
            )
    out["w1_width_anchor_ambiguity_r184"] = {
        "rows": w_rows,
        "widths_with_zero_leak": sorted(
            {r["width"] for r in w_rows if r["max_leak"] == 0}
        ),
        "note": (
            "every width 1..4 admits an anchor with leak 0 (width 1 needs "
            "anchor 0, widths >= 2 admit anchors -1 and 0); the width-2 "
            "anchors -1 and 0 have identical profiles and identical leak 0"
        ),
    }

    # W2: background dependence of the C1 verdict on the same presentation
    bg_rows = []
    for pid, alt in (("r110_glider_a", "0"), ("r184_car", "1"), ("r184_car", "01")):
        prep = preps[pid]
        rule = prep["preset"]["rule"]
        n = prep["preset"]["n"]
        horizon = prep["preset"]["horizon"]
        rows = prep["rows"]
        orbits = orbit_cache[rule]
        alt_orbits = [
            o
            for o in orbits
            if C.canonical_rotation(o["base_word"]) == C.canonical_rotation(alt)
            and n % o["p"] == 0
        ]
        for o in alt_orbits:
            bg = C.background_rows(o, n, horizon, 0, 0)
            dm = C.defect_masks(rows, bg)
            rep = K.symmetry_defect_report(
                dm, n, horizon, CAPS["c1_width_cap"], CAPS["c1_q_cap"], CAPS["c1_d_cap"]
            )
            bg_rows.append(
                {
                    "presentation": pid,
                    "background_p": o["p"],
                    "background_word": o["base_word"],
                    "max_defect": max(d.bit_count() for d in dm),
                    "n_components": rep["n_components"],
                    "any_localized_rigid": any(
                        c["localized"] and c["rigid"] is not None
                        for c in rep["components"]
                    ),
                    "best_component_max_hull_width": max(
                        (c["max_hull_width"] for c in rep["components"]),
                        default=0,
                    ),
                }
            )
    out["w2_background_dependence"] = bg_rows

    # W3: objective-weight dependence (Rule 54 glider, word readout)
    prep = preps["r54_glider"]
    defects = prep["defects"]
    n = prep["preset"]["n"]
    horizon = prep["preset"]["horizon"]
    cands = []
    for w in (1, 2, 3):
        for a in (0, 1, 2):
            prof = C.block_frame_transducer(54, w, 1, 1, "word")["profile"]
            cands.append(
                {
                    "width": w,
                    "anchor": a,
                    "profile": prof,
                    "max_leak": K.frame_leak(defects, n, horizon, 1, 1, a, w),
                }
            )
    w3 = {}
    for g in ("0", "1/2", "1", "3/2", "2"):
        gamma = Fraction(g)
        mm = K.objective_minimizers(cands, gamma)
        w3[g] = {
            "best_value": mm["best_value"],
            "n_minimizers": mm["n_minimizers"],
            "widths": sorted({c["width"] for c in mm["minimizers"]}),
            "leaks": sorted({c["max_leak"] for c in mm["minimizers"]}),
        }
    out["w3_weight_dependence_r54"] = {
        "gamma_table": w3,
        "threshold": "1",
        "note": (
            "w=1 (leak 1, state_bits 1) gives J=1+gamma; w=2 (leak 0, "
            "state_bits 2) gives J=2; they tie at gamma=1"
        ),
    }

    # W4: cost-profile collision (Rule 184 w=1 moving vs static)
    p_move = C.block_frame_transducer(184, 1, 1, 1, "edge")["profile"]
    p_static = C.block_frame_transducer(184, 1, 1, 0, "edge")["profile"]
    out["w4_profile_collision_r184"] = {
        "moving_profile": p_move,
        "static_profile": p_static,
        "profiles_equal": p_move == p_static,
        "moving_leak": K.frame_leak(
            preps["r184_car"]["defects"], 24, 12, 1, 1, 0, 1
        ),
        "static_leak": K.frame_leak(
            preps["r184_car"]["defects"], 24, 12, 1, 0, 0, 1
        ),
    }

    # W5: circular hull non-uniqueness (tied maximal gaps)
    out["w5_hull_tie"] = {
        "sites": [0, 3],
        "n": 6,
        "hull": C.circular_hull([0, 3], 6),
        "unique_witness": C.circular_hull([0, 2], 6),
        "note": (
            "two equally spaced cars on a 6-ring: the minimal circular hull is "
            "not unique (arcs [0,4] and [3,4]); the single-object decomposition "
            "requires the causal component decomposition, not the global hull"
        ),
    }

    # W6: causal depth dilation ambiguity (from C2, exact identity)
    dil = []
    for k in (0, 1, 2):
        row = {"k": k}
        for pid in preps:
            prep = preps[pid]
            rule = prep["preset"]["rule"]
            n = prep["preset"]["n"]
            horizon = prep["preset"]["horizon"]
            rep = K.causal_state_report(
                rule, prep["rows"], n, horizon, k, prep["bg"]
            )
            br = rep["background_relative"]
            row[pid] = {
                "cs_defect_counts_t0": br["cs_defect_count_by_time"].get("0"),
                "dilation_mismatches": br["dilation_identity_mismatches"],
                "residual_boundary_mismatches": br[
                    "residual_boundary_identity_mismatches"
                ],
            }
        dil.append(row)
    out["w6_causal_depth_ambiguity"] = dil

    # W7: readout-encoding dependence (leading-bit readout collapses state_bits)
    ro_rows = []
    for rule in (110, 54, 184, 30):
        for w in (1, 2, 3, 4):
            prof = {
                ro: C.block_frame_transducer(rule, w, 1, 1, ro)["profile"][
                    "state_bits"
                ]
                for ro in ("word", "edge", "leading", "trailing")
            }
            ro_rows.append({"rule": rule, "width": w, "state_bits": prof})
    out["w7_readout_encoding"] = ro_rows

    # W8: causal states are coarser than the past word (defects invisible)
    fib_rows = []
    for rule in (110, 54, 184, 30):
        for k in (1, 2):
            pw = 4 * k + 1
            if pw > CAPS["c2_max_past_width_for_full_quotient"]:
                continue
            for name, pword in (
                ("zero_past", 0),
                ("alt_past", C.word_to_int(("01" * ((pw + 1) // 2))[:pw])),
            ):
                fut = C.shrink_block(pword, pw, rule, k)
                fibre = [
                    w for w in range(1 << pw) if C.shrink_block(w, pw, rule, k) == fut
                ]
                fib_rows.append(
                    {
                        "rule": rule,
                        "k": k,
                        "background_past": name,
                        "past_word": pword,
                        "future_readout": fut,
                        "fiber_size": len(fibre),
                        "n_other_members": len(fibre) - 1,
                        "example_other_member": next(
                            (w for w in fibre if w != pword), None
                        ),
                    }
                )
    out["w8_causal_state_blindness"] = {
        "rows": fib_rows,
        "note": (
            "for every rule and depth k in {1,2} the fibre of the background "
            "past word contains distinct (defect) past words with the same "
            "causal state: those defects are invisible to the causal-state "
            "criterion at depth k"
        ),
    }
    return out


# ---------------------------------------------------------------------------
# E8 - agreement matrix between criteria
# ---------------------------------------------------------------------------


def e8_agreement(preps: Dict[str, Dict], c1: Dict, c2: Dict, c3: Dict) -> Dict:
    out: Dict = {}
    for pid, prep in preps.items():
        c1p = c1[pid]
        c2p = c2[pid]
        # primary object = component with the largest total_cells
        comps = c1p["components"]
        prim = max(comps, key=lambda c: c["total_cells"]) if comps else None
        pa = prim.get("phase_aligned") if prim else None
        agreement = {
            "c1_intrinsic_constant_window_width": (
                pa["constant_window_width"] if pa else None
            ),
            "c1_steady_max_hull_width": (
                pa["steady_max_hull_width"] if pa else None
            ),
            "c1_rigid": prim["rigid"] if prim else None,
            "c2_residual_walls_equal_defect_boundary_k0": (
                c2p["0"]["background_relative"][
                    "residual_boundary_identity_mismatches"
                ]
                == 0
            ),
            "c2_residual_walls_equal_defect_boundary_k1": (
                c2p["1"]["background_relative"][
                    "residual_boundary_identity_mismatches"
                ]
                == 0
            ),
            "c2_dilation_identity_all_depths": all(
                c2p[str(k)]["background_relative"]["dilation_identity_mismatches"]
                == 0
                for k in CAPS["c2_depths"]
            ),
            "c2_plain_walls_background_t0": c2p["0"]["background_relative"][
                "background_plain_wall_count_by_time"
            ].get("0"),
            "c2_plain_walls_object_t0": c2p["0"]["wall_count_by_time"].get("0"),
        }
        if pid in c3:
            mm = c3[pid]["minimizers_by_weight"]
            for key in ("beta=0,gamma=0", "beta=0,gamma=2", "beta=0,gamma=3"):
                if key in mm:
                    widths = sorted({c["width"] for c in mm[key]["minimizers"]})
                    leaks = sorted({c["max_leak"] for c in mm[key]["minimizers"]})
                    agreement[f"c3_widths_at_{key}"] = widths
                    agreement[f"c3_leaks_at_{key}"] = leaks
                    agreement[f"c3_n_minimizers_at_{key}"] = mm[key][
                        "n_minimizers"
                    ]
        out[pid] = agreement
    return out
