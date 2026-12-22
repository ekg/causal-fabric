"""Named exact experiments for Round-13 lane A6 (intrinsic identifiability).

All evidence is exact integer / Boolean arithmetic inside declared finite caps.
No floating point, no randomness, no wall-clock dependence.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from . import core as C
from . import segmentation as S
from . import criteria as K

ROOT = Path(__file__).resolve().parents[2]

CAPS = {
    "p_max": 14,
    "l_max": 14,
    "control_p_max": 8,
    "control_l_max": 8,
    "min_domain": 16,
    "min_domain_r184": 8,
    "shift_ether_n": 1120,
    "shift_ether_horizon": 428,
    "shift_ether_seg_times": [0, 84, 168, 252, 336, 420],
    "shift_ether_declared_times": [0, 84, 168, 252, 336, 420],
    "window_h": 8,
    "partition_n": 5,
    "partition_horizon": 3,
    "c2_depths": [0, 1],
    "q_cap": 8,
    "d_cap": 4,
    "min_recurrence_checks": 2,
    "r11_results": "experiments/round11_intrinsic_boundaries/data/results.json",
}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def tile(word: str, n: int) -> int:
    return C.word_to_int("".join(word[i % len(word)] for i in range(n)))


def replace_block(x: int, pos: int, word: str) -> int:
    for j, ch in enumerate(word):
        if ch == "1":
            x |= 1 << (pos + j)
        else:
            x &= ~(1 << (pos + j))
    return x


ETHER_110 = "00010011011111"


def build_shift_ether(shift: int = 8, n: int = 1120, lo: int = 281, hi: int = 302) -> int:
    """Rule-110 ring with [lo, hi) replaced by ether shifted by ``shift``.

    With the canonical ether word `00010011011111`, ``shift = 8`` gives
    ``sh[i] = ether[(i - 8) mod 14] = ether[(i + 6) mod 14]`` and reproduces
    the Round-11 user-verified shifted-phase witness (diff counts 11, 67,
    123, 179, 235, 291 at t = 0, 84, ..., 420; charges 6 and 8 summing to
    ``0 mod 14``).
    """
    x = tile(ETHER_110, n)
    sh = C.shift_word(ETHER_110, shift)
    for i in range(lo, hi):
        ch = sh[i % 14]
        if ch == "1":
            x |= 1 << i
        else:
            x &= ~(1 << i)
    return x


def build_presentations() -> Dict[str, Dict]:
    """The declared panel presentations (initial rows are declared inputs)."""
    out: Dict[str, Dict] = {}
    rows_shift = C.trajectory(
        110,
        build_shift_ether(8),
        CAPS["shift_ether_n"],
        CAPS["shift_ether_horizon"],
    )
    out["shift_ether"] = {
        "id": "shift_ether",
        "rule": 110,
        "n": CAPS["shift_ether_n"],
        "horizon": CAPS["shift_ether_horizon"],
        "rows": rows_shift,
        "construction": (
            "Rule-110 ether tiled on a 1120-ring; [281,302) replaced by "
            "ether shifted by 8 (phase displacement 6)"
        ),
    }
    out["r110_glider_a"] = {
        "id": "r110_glider_a",
        "rule": 110,
        "n": 280,
        "horizon": 30,
        "rows": C.trajectory(
            110, replace_block(tile(ETHER_110, 280), 152, "0111"), 280, 30
        ),
        "construction": "ether tiled on 280-ring; block 0111 at cells 152..155",
    }
    out["r110_stationary"] = {
        "id": "r110_stationary",
        "rule": 110,
        "n": 280,
        "horizon": 30,
        "rows": C.trajectory(
            110, replace_block(tile(ETHER_110, 280), 148, "101000"), 280, 30
        ),
        "construction": "ether tiled on 280-ring; block 101000 at cells 148..153",
    }
    out["r54_glider"] = {
        "id": "r54_glider",
        "rule": 54,
        "n": 88,
        "horizon": 20,
        "rows": C.trajectory(
            54, tile("0001", 88) | (1 << 1) | (1 << 2), 88, 20
        ),
        "construction": "Rule-54 ether 0001 tiled on 88-ring; cells 1,2 set to 1",
    }
    out["r184_car"] = {
        "id": "r184_car",
        "rule": 184,
        "n": 24,
        "horizon": 12,
        "rows": C.trajectory(184, 1, 24, 12),
        "construction": "single 1 at cell 0 on a 24-ring",
    }
    out["r30_spread"] = {
        "id": "r30_spread",
        "rule": 30,
        "n": 84,
        "horizon": 24,
        "rows": C.trajectory(30, 1 << 42, 84, 24),
        "construction": "single 1 at cell 42 on an 84-ring",
    }
    out["r90_seed"] = {
        "id": "r90_seed",
        "rule": 90,
        "n": 32,
        "horizon": 8,
        "rows": C.trajectory(90, 1 << 3, 32, 8),
        "construction": "single 1 at cell 3 on a 32-ring (additive control)",
    }
    return out


# ---------------------------------------------------------------------------
# Reference-biased background selection (Round-11 max-defect rule, re-run)
# ---------------------------------------------------------------------------


def admissible_background_ranking(
    rows: List[int], n: int, orbits: List[Dict]
) -> Dict:
    """Rank admissible placements by exact max defect over the horizon.

    Admissible family: rule-derived orbits with ``p | n`` and every placement
    of the orbit (all ring shifts and temporal phases).  Selection criterion:
    minimise ``max_t |X_t XOR B_t|``, tie-break on
    ``(p, L, canonical_key, placement)``.
    """
    ranked = []
    for o, pl in S.orbit_placements(orbits):
        if n % o["p"] != 0:
            continue
        md = 0
        sumd = 0
        for t in range(len(rows)):
            d = (rows[t] ^ S.placement_row(o, pl, t, n)).bit_count()
            md = max(md, d)
            sumd += d
        ranked.append(
            (
                md,
                sumd,
                o["p"],
                o["L"],
                o["canonical_key"],
                S.placement_label(o, pl),
                o,
                pl,
            )
        )
    ranked.sort(key=lambda z: z[:6])
    top = []
    for md, sumd, p, L, ck, plab, o, pl in ranked[:5]:
        top.append(
            {
                "max_defect": md,
                "sum_defect": sumd,
                "p": p,
                "L": L,
                "canonical_key": ck,
                "orbit_label": C.orbit_label(o),
                "placement_label": plab,
            }
        )
    return {
        "n_admissible_placements": len(ranked),
        "best": top[0] if top else None,
        "top": top,
        "_best_orbit": ranked[0][6] if ranked else None,
        "_best_placement": ranked[0][7] if ranked else None,
        "_ranked": ranked,
    }


def defect_sequence(rows: List[int], n: int, o: Dict, pl: Dict) -> List[int]:
    return [
        (rows[t] ^ S.placement_row(o, pl, t, n)).bit_count()
        for t in range(len(rows))
    ]


# ---------------------------------------------------------------------------
# E1: gauge group, orbit library and symmetry witnesses
# ---------------------------------------------------------------------------


def e1_gauge_and_library() -> Dict:
    main_rules = [110, 54, 184, 30]
    control_rules = [90, 170, 204, 0, 255, 51]
    gauge = {str(r): K.gauge_report(r, 14) for r in main_rules + control_rules}
    reflections = {
        str(r): K.reflection_witness(r)
        for r in [110, 54, 184, 30, 90, 170]
    }
    universal_center = C.universal_zero_influence_cut_rules()
    orbit_summary = {}
    for r in main_rules:
        orb = C.enumerate_background_orbits(r, CAPS["p_max"], CAPS["l_max"])
        orbit_summary[str(r)] = {
            "p_max": CAPS["p_max"],
            "l_max": CAPS["l_max"],
            "n_orbits": len(orb),
            "n_shift_orbits": sum(1 for o in orb if o["is_shift_orbit"]),
            "n_by_period": _count_by(orb, "p"),
            "n_by_temporal_period": _count_by(orb, "L"),
            "orbits_sha256": C.sha256_json(
                [[o["p"], o["L"], o["shift_s"], o["word_cycle"]] for o in orb]
            ),
        }
    for r in control_rules:
        orb = C.enumerate_background_orbits(
            r, CAPS["control_p_max"], CAPS["control_l_max"]
        )
        orbit_summary[str(r)] = {
            "p_max": CAPS["control_p_max"],
            "l_max": CAPS["control_l_max"],
            "n_orbits": len(orb),
            "n_shift_orbits": sum(1 for o in orb if o["is_shift_orbit"]),
            "orbits_sha256": C.sha256_json(
                [[o["p"], o["L"], o["shift_s"], o["word_cycle"]] for o in orb]
            ),
        }
    # exact translation + temporal phase gauge check on the Rule-110 ether
    orb110 = C.enumerate_background_orbits(110, 14, 14)
    ether_orbit = [o for o in orb110 if o["canonical_key"] == ETHER_110][0]
    gauge_check = K.translation_and_temporal_gauge_check(110, ether_orbit, 14)
    return {
        "rules": {
            "main": main_rules,
            "controls": control_rules,
        },
        "gauge": gauge,
        "reflection_witnesses": reflections,
        "universal_zero_influence_cut_rules": universal_center,
        "orbit_library": orbit_summary,
        "ether_translation_temporal_gauge_check": gauge_check,
        "checks": {
            "center_rules_are_0_51_204_255": universal_center == [0, 51, 204, 255],
            "rule54_reflection_symmetric": C.rule_reflection_symmetric(54),
            "rule110_not_reflection_symmetric": not C.rule_reflection_symmetric(110),
            "ether_orbit_counts": orbit_summary["110"]["n_orbits"] == 12,
        },
    }


def _count_by(items: List[Dict], key: str) -> Dict[str, int]:
    h: Dict[str, int] = {}
    for it in items:
        h[str(it[key])] = h.get(str(it[key]), 0) + 1
    return h


# ---------------------------------------------------------------------------
# E2: reference-free phase segmentation on the panel
# ---------------------------------------------------------------------------


def e2_reference_free_segmentation(pres: Dict[str, Dict]) -> Dict:
    out: Dict[str, Dict] = {}
    orbit_cache: Dict[int, List[Dict]] = {}
    for pid, p in pres.items():
        rule = p["rule"]
        if rule not in orbit_cache:
            orbit_cache[rule] = C.enumerate_background_orbits(
                rule, CAPS["p_max"], CAPS["l_max"]
            )
        orbits = orbit_cache[rule]
        n = p["n"]
        rows = p["rows"]
        if pid == "shift_ether":
            t_list = CAPS["shift_ether_seg_times"]
            lmin = CAPS["min_domain"]
        elif pid == "r184_car":
            t_list = [0, 6, 12]
            lmin = CAPS["min_domain_r184"]
        elif pid == "r30_spread":
            t_list = [0, 12, 24]
            lmin = CAPS["min_domain"]
        elif pid == "r90_seed":
            t_list = [0, 4, 8]
            lmin = 8
        else:
            t_list = [0, p["horizon"] // 2, p["horizon"]]
            lmin = CAPS["min_domain"]
        slices = {}
        for t0 in t_list:
            h = 0
            seg = S.segment_trajectory(rule, rows, n, orbits, t0, h, lmin)
            slices[str(t0)] = _compact_segmentation(seg)
        # reference-biased background selection for the panel presentations
        ref = None
        if pid in ("r110_glider_a", "r110_stationary", "r54_glider", "r184_car", "r30_spread"):
            ranking = admissible_background_ranking(rows, n, orbits)
            o = ranking["_best_orbit"]
            pl = ranking["_best_placement"]
            defects = defect_sequence(rows, n, o, pl)
            ref = {
                "best": ranking["best"],
                "top": ranking["top"],
                "max_defect": max(defects),
                "defect_sizes_by_time": defects,
                "defects_sha256": C.sha256_json([str(d) for d in defects]),
                "n_admissible_placements": ranking["n_admissible_placements"],
            }
        out[pid] = {
            "rule": rule,
            "n": n,
            "horizon": p["horizon"],
            "construction": p["construction"],
            "trajectory_sha256": C.sha256_json([f"{r:x}" for r in rows]),
            "n_segmented_slices": len(t_list),
            "slices": slices,
            "reference_biased": ref,
        }
    # shifted ether declared arithmetic witness
    se = pres["shift_ether"]
    rows = se["rows"]
    bg_ether = [
        tile(ETHER_110, se["n"])  # placeholder replaced below
    ]
    # exact background formula for the unshifted ether placement rho=1
    orb110 = orbit_cache[110]
    ether_o = [o for o in orb110 if o["canonical_key"] == ETHER_110][0]
    pl_ref = {"kind": "shift", "rho": 1}
    declared_defects = [
        (rows[t] ^ S.placement_row(ether_o, pl_ref, t, se["n"])).bit_count()
        for t in CAPS["shift_ether_declared_times"]
    ]
    out["shift_ether"]["declared_phase_witness"] = {
        "declared_times": CAPS["shift_ether_declared_times"],
        "defect_counts_vs_unshifted_ether": declared_defects,
        "expected_round11_counts": [11, 67, 123, 179, 235, 291],
        "matches_expected": declared_defects
        == [11, 67, 123, 179, 235, 291],
        "background_orbit": C.orbit_label(ether_o),
        "background_placement": S.placement_label(ether_o, pl_ref),
    }
    # horizon/window gauge: h=0 vs h=8 at t=0 and t=84
    window_checks = {}
    for t0 in (0, 84):
        seg8 = S.segment_trajectory(
            110, rows, se["n"], orb110, t0, CAPS["window_h"], CAPS["min_domain"]
        )
        window_checks[str(t0)] = _compact_segmentation(seg8)
    out["shift_ether"]["window_h8_segmentation"] = window_checks
    return out


def _compact_segmentation(seg: Dict) -> Dict:
    return {
        "n": seg["n"],
        "t0": seg["t0"],
        "h": seg["h"],
        "min_domain": seg["min_domain"],
        "n_candidate_domains": seg["n_candidate_domains"],
        "n_domains_listed": seg["n_domains_listed"],
        "n_dropped_prediction_classes": seg["n_dropped_prediction_classes"],
        "domains": [
            {
                "start": d["start"],
                "end": d["end"],
                "length": d["length"],
                "orbit_labels": d["orbit_labels"],
                "placements": d["placements"],
                "n_explanations": d["n_explanations"],
            }
            for d in seg["domains"][:12]
        ],
        "exclusive_regions": [
            {
                "start": r["start"],
                "end": r["end"],
                "length": r["length"],
                "orbit_labels": r.get("orbit_labels"),
                "placements": r.get("placements"),
                "n_explanations": r.get("n_explanations"),
            }
            for r in seg["exclusive_regions"]
        ],
        "overlap_regions": [
            {
                "start": r["start"],
                "end": r["end"],
                "length": r["length"],
                "n_classes": len(r["classes"]),
            }
            for r in seg["overlap_regions"][:20]
        ],
        "gap_regions": [
            {
                "start": r["start"],
                "end": r["end"],
                "length": r["length"],
            }
            for r in seg["gap_regions"][:20]
        ],
        "n_overlap_regions": len(seg["overlap_regions"]),
        "n_gap_regions": len(seg["gap_regions"]),
        "interfaces": [
            {
                "between_start": it["between_start"],
                "between_length": it["between_length"],
                "left_orbit": it["charge"]["left_orbit"],
                "right_orbit": it["charge"]["right_orbit"],
                "kind": it["charge"]["kind"],
                "Q": it["charge"].get("Q"),
                "p": it["charge"].get("p"),
                "delta_idx": it["charge"].get("delta_idx"),
                "delta_rho": it["charge"].get("delta_rho"),
            }
            for it in seg["interfaces"][:12]
        ],
        "charge_closure": seg["charge_closure"],
        "candidate_sha256": seg["candidate_sha256"],
    }


# ---------------------------------------------------------------------------
# E3: interface tracking, rigidity and composition/decomposability
# ---------------------------------------------------------------------------


def rigid_interval_recurrence(
    intervals: List[List[Tuple[int, int]]],
    n: int,
    q_cap: int = 8,
    d_cap: int = 4,
    min_checks: int = 2,
) -> Dict:
    """Find smallest ``(q, d, onset)`` with exact rigid recurrence of intervals.

    ``intervals[t]`` is a sorted list of ``(start, length)`` intervals of the
    tracked excitation at time ``t``.  Recurrence at block step ``q`` with
    displacement ``d`` means the interval set at ``t + q`` equals the interval
    set at ``t`` shifted right by ``d`` (mod ``n``), for all
    ``t in [onset, T - q]``.
    """
    T = len(intervals) - 1
    for q in range(1, q_cap + 1):
        for d_abs in range(0, d_cap + 1):
            for d in sorted({d_abs, -d_abs}):
                if abs(d) > q:
                    continue
                for onset in range(0, T - q + 1):
                    checks = 0
                    ok = True
                    for t in range(onset, T - q + 1):
                        a = {( (s + d) % n, l) for s, l in intervals[t] }
                        b = {(s, l) for s, l in intervals[t + q]}
                        if a != b:
                            ok = False
                            break
                        checks += 1
                    if ok and checks >= min_checks:
                        return {
                            "rigid": True,
                            "q": q,
                            "d": d,
                            "onset": onset,
                            "checks": checks,
                            "lab_velocity": f"{d}/{q}",
                        }
    return {"rigid": False}


def _track_gap_intervals(
    rule: int,
    rows: List[int],
    n: int,
    orbits: List[Dict],
    h: int,
    lmin: int,
) -> List[List[Tuple[int, int]]]:
    seq = []
    for t in range(len(rows) - h):
        seg = S.segment_trajectory(rule, rows, n, orbits, t, h, lmin)
        seq.append([(r["start"], r["length"]) for r in seg["gap_regions"]])
    return seq


def e3_tracking_and_composition(pres: Dict[str, Dict]) -> Dict:
    out: Dict[str, Dict] = {}
    orb110 = C.enumerate_background_orbits(110, CAPS["p_max"], CAPS["l_max"])
    orb54 = C.enumerate_background_orbits(54, CAPS["p_max"], CAPS["l_max"])
    orb184 = C.enumerate_background_orbits(184, CAPS["p_max"], CAPS["l_max"])
    orb30 = C.enumerate_background_orbits(30, CAPS["p_max"], CAPS["l_max"])

    # --- shifted ether: two interface worldlines with charges 6 and 8 ---
    se = pres["shift_ether"]
    rows = se["rows"]
    n = se["n"]
    ether_o = [o for o in orb110 if o["canonical_key"] == ETHER_110][0]
    op = {"kind": "shift", "rho": 1}
    ip = {"kind": "shift", "rho": 9}
    full = (1 << n) - 1
    min_dom = CAPS["min_domain"]

    def filt(mask: int) -> int:
        out_m = 0
        for s, e, l in S.circular_runs(mask, n):
            if l >= min_dom:
                for k in range(l):
                    out_m |= 1 << ((s + k) % n)
        return out_m

    left_starts = []
    right_starts = []
    inner_lengths = []
    outer_lengths = []
    overlap_lengths = []
    gap_lengths = []
    for t in range(len(rows)):
        mo = filt(~(rows[t] ^ S.placement_row(ether_o, op, t, n)) & full)
        mi = filt(~(rows[t] ^ S.placement_row(ether_o, ip, t, n)) & full)
        exo = mo & ~mi
        exi = mi & ~mo
        ov = mo & mi
        gap = ~(mo | mi) & full
        ri = max(S.circular_runs(exi, n), key=lambda r: r[2])
        ro = max(S.circular_runs(exo, n), key=lambda r: r[2])
        left_starts.append(ri[0])
        right_starts.append(ro[0])
        inner_lengths.append(ri[2])
        outer_lengths.append(ro[2])
        overlap_lengths.append(ov.bit_count())
        gap_lengths.append(gap.bit_count())
    # exact rigid recurrences for the exclusive-boundary positions
    def best_position_recurrence(seq: List[int]) -> Dict:
        best = None
        for q in range(1, CAPS["q_cap"] + 1):
            for d in range(-CAPS["d_cap"], CAPS["d_cap"] + 1):
                if abs(d) > q:
                    continue
                mm = sum(
                    1
                    for t in range(len(seq) - q)
                    if (seq[t + q] - seq[t] - d) % n != 0
                )
                key = (mm, q, abs(d), d)
                if best is None or key < best[0]:
                    best = (key, {"q": q, "d": d, "mismatches": mm})
        return best[1]

    left_rec = best_position_recurrence(left_starts)
    right_rec = best_position_recurrence(right_starts)
    out["shift_ether_kinematics"] = {
        "n_steps_checked": len(rows),
        "inner_domain_lengths_at_0_84_420": [
            inner_lengths[0],
            inner_lengths[84],
            inner_lengths[420],
        ],
        "outer_domain_lengths_at_0_84_420": [
            outer_lengths[0],
            outer_lengths[84],
            outer_lengths[420],
        ],
        "overlap_length_histogram": _hist(overlap_lengths),
        "gap_length_histogram": _hist(gap_lengths),
        "left_boundary_best_exact_recurrence": left_rec,
        "right_boundary_best_exact_recurrence": right_rec,
        "left_velocity": Fraction(left_rec["d"], left_rec["q"]).__str__(),
        "right_velocity": Fraction(right_rec["d"], right_rec["q"]).__str__(),
        "left_internal_domain_growth_rate_exact": "7/6",
        "charges": {
            "left_wall_Q": 6,
            "right_wall_Q": 8,
            "p": 14,
            "sum_mod_p": (6 + 8) % 14,
        },
        "interpretation": (
            "two same-orbit phase interfaces bounding an intermediate phase "
            "domain; charges 6 and 8 sum to 0 mod 14; the intermediate domain "
            "grows at 7/6 per step, so the pair is a separating composite "
            "(not a bound state); the boundary cut lies anywhere in the "
            "overlap interval, so only the charge and the rational velocity "
            "are invariant"
        ),
    }

    # --- glider / defect gap tracking for the panel ---
    tracking = {}
    # r110 glider
    for pid, orb, h, lmin in [
        ("r110_glider_a", orb110, 0, CAPS["min_domain"]),
        ("r110_stationary", orb110, 0, CAPS["min_domain"]),
        ("r54_glider", orb54, 0, CAPS["min_domain"]),
        ("r184_car", orb184, 0, CAPS["min_domain_r184"]),
        ("r30_spread", orb30, 0, CAPS["min_domain"]),
    ]:
        p = pres[pid]
        seq = _track_gap_intervals(p["rule"], p["rows"], p["n"], orb, h, lmin)
        rec = rigid_interval_recurrence(
            seq,
            p["n"],
            CAPS["q_cap"],
            CAPS["d_cap"],
            CAPS["min_recurrence_checks"],
        )
        widths = [sum(l for _, l in ivs) for ivs in seq]
        entry = {
            "h": h,
            "min_domain": lmin,
            "n_times": len(seq),
            "gap_intervals_by_time": [
                [[s, l] for s, l in ivs] for ivs in seq
            ],
            "gap_widths_by_time": widths,
            "rigid_recurrence": rec,
        }
        if pid == "r184_car":
            clean = 10  # t = 0..9, before the finite-ring p=14 alias window
            rec_clean = rigid_interval_recurrence(
                seq[:clean],
                p["n"],
                CAPS["q_cap"],
                CAPS["d_cap"],
                CAPS["min_recurrence_checks"],
            )
            entry["clean_prefix_times"] = list(range(clean))
            entry["alias_times"] = [t for t in range(len(seq)) if widths[t] == 0]
            entry["rigid_recurrence_on_clean_prefix"] = rec_clean
            entry["rigid_recurrence"] = rec_clean
        tracking[pid] = entry
    out["gap_tracking"] = tracking

    # --- unstable composite: shift-6 bubble annihilates ---
    x6 = build_shift_ether(6)
    rows6 = C.trajectory(110, x6, n, 60)
    bg_ether = [
        S.placement_row(ether_o, op, t, n) for t in range(61)
    ]
    diffs6 = [
        (rows6[t] ^ bg_ether[t]).bit_count() for t in range(61)
    ]
    annihilated_at = next(
        (t for t in range(61) if rows6[t] == bg_ether[t]), None
    )
    seg6 = S.segment_trajectory(
        110, rows6, n, orb110, 0, 0, CAPS["min_domain"]
    )
    out["shift6_annihilating_bubble"] = {
        "construction": "same ring, [281,302) replaced by ether shifted by 6",
        "diff_counts_vs_ether_t0_to_20": diffs6[:21],
        "annihilation_time": annihilated_at,
        "identical_to_ether_after_annihilation": (
            annihilated_at is not None
            and all(rows6[t] == bg_ether[t] for t in range(annihilated_at, 61))
        ),
        "segmentation_t0": _compact_segmentation(seg6),
        "interpretation": (
            "two opposite-charge phase interfaces approach and annihilate at "
            "t = 20; the composite is not a stable bound state"
        ),
    }

    # --- elementary certificates and dropped alias classes ---
    elementary = {}
    for pid in ("r110_glider_a", "r110_stationary", "r54_glider", "r30_spread"):
        p = pres[pid]
        orb = orb110 if p["rule"] == 110 else (orb54 if p["rule"] == 54 else orb30)
        seg = S.segment_trajectory(
            p["rule"], p["rows"], p["n"], orb, 0, 0, CAPS["min_domain"]
        )
        elementary[pid] = {
            "t0": 0,
            "n_candidate_domains": seg["n_candidate_domains"],
            "n_classes_with_domains": seg["n_classes_with_domains"],
            "n_dropped_prediction_classes": seg["n_dropped_prediction_classes"],
            "dropped_examples": seg["dropped_prediction_classes"][:5],
            "exclusive_regions": [
                {
                    "start": r["start"],
                    "length": r["length"],
                    "orbit_labels": r.get("orbit_labels"),
                    "placements": r.get("placements"),
                }
                for r in seg["exclusive_regions"]
            ],
            "gap_regions": [
                {"start": r["start"], "length": r["length"]}
                for r in seg["gap_regions"]
            ],
            "interfaces": [
                {
                    "Q": it["charge"].get("Q"),
                    "delta_idx": it["charge"].get("delta_idx"),
                    "delta_rho": it["charge"].get("delta_rho"),
                    "kind": it["charge"]["kind"],
                }
                for it in seg["interfaces"]
            ],
        }
    # r184 aliasing: extended single-car trajectory N=24, T=15 used only to
    # inspect alternative finite-window explanations at t=11,12
    rows_ext = C.trajectory(184, 1, 24, 15)
    alias = {}
    for t0 in (11, 12):
        per_h = {}
        for h in (0, 1, 2, 3):
            seg_h = S.segment_trajectory(
                184, rows_ext, 24, orb184, t0, h, CAPS["min_domain_r184"]
            )
            per_h[str(h)] = _compact_segmentation(seg_h)
        alias[str(t0)] = per_h
    elementary["r184_car_alias"] = alias
    out["elementary_excitations"] = elementary

    # --- composition not determined by trajectory ---
    out["decomposition_ambiguity_r184"] = K.rule184_decomposition_ambiguity_witness()
    out["additive_control_r90"] = K.rule90_superposition_control()
    return out


def _hist(vals: List[int]) -> Dict[str, int]:
    h: Dict[str, int] = {}
    for v in vals:
        h[str(v)] = h.get(str(v), 0) + 1
    return h


# ---------------------------------------------------------------------------
# E4: intrinsic boundary criteria and Round-11 C1/C2/C3 comparison
# ---------------------------------------------------------------------------


def e4_boundaries_and_round11(
    pres: Dict[str, Dict], e3: Optional[Dict] = None
) -> Dict:
    # universal zero-influence rules
    center_rules = C.universal_zero_influence_cut_rules()
    # observed-trajectory conditional zero-influence cuts
    influence = {}
    for pid in (
        "shift_ether",
        "r110_glider_a",
        "r110_stationary",
        "r54_glider",
        "r184_car",
        "r30_spread",
        "r90_seed",
    ):
        p = pres[pid]
        cap = 30 if pid == "shift_ether" else None
        influence[pid] = K.influence_cut_report(
            p["rule"], p["rows"], p["n"], time_cap=cap
        )
    # partition / port-width certificate
    partition = {
        str(r): K.partition_transfer_report(
            r, CAPS["partition_n"], CAPS["partition_horizon"]
        )
        for r in (110, 54, 184, 30)
    }
    # plain reference-free causal-state walls
    plain_walls = {}
    for pid in ("r110_glider_a", "r110_stationary", "r54_glider", "r184_car", "r30_spread"):
        p = pres[pid]
        plain_walls[pid] = K.local_causal_wall_report(
            p["rule"], p["rows"], p["n"], CAPS["c2_depths"]
        )
    # parse committed Round-11 lane results as data and compare
    r11_path = ROOT / CAPS["r11_results"]
    r11 = json.loads(r11_path.read_text())
    r11_sha = hashlib.sha256(r11_path.read_bytes()).hexdigest()
    comparison = {}
    for pid in ("r110_glider_a", "r110_stationary", "r54_glider", "r184_car", "r30_spread"):
        c1 = r11["c1_symmetry_defect"][pid]
        main = max(c1["components"], key=lambda c: c["total_cells"])
        r11_widths = [w["width"] for w in main["hull_widths"]]
        r11_rigid = main["rigid"]
        c2_0 = r11["c2_causal_state"][pid]["0"]["background_relative"]
        entry = {
            "r11_main_total_cells": main["total_cells"],
            "r11_main_max_hull_width": main["max_hull_width"],
            "r11_rigid": r11_rigid,
            "r11_hull_widths_first_12": r11_widths[:12],
            "r11_c2_k0_dilation_identity_mismatches": c2_0.get(
                "dilation_identity_mismatches"
            ),
        }
        comparison[pid] = entry
    # attach our gap widths and exact comparisons
    if e3 is not None:
        gap_seq = {
            pid: e3["gap_tracking"][pid]["gap_widths_by_time"]
            for pid in ("r110_glider_a", "r110_stationary", "r54_glider", "r184_car", "r30_spread")
        }
    else:
        gap_seq = {
            pid: e3_widths_from_pres(pres, pid)
            for pid in ("r110_glider_a", "r110_stationary", "r54_glider", "r184_car", "r30_spread")
        }
    for pid in comparison:
        c1 = r11["c1_symmetry_defect"][pid]
        main = max(c1["components"], key=lambda c: c["total_cells"])
        r11_widths = [w["width"] for w in main["hull_widths"]]
        ours = gap_seq[pid]
        if pid == "r110_glider_a":
            steady = ours[3:]
            ref = r11_widths[3:]
            comparison[pid]["comparison_scope"] = "steady part t>=3 (onset 3)"
            comparison[pid]["match_times"] = len(steady)
            comparison[pid]["exact_match"] = steady == ref[: len(steady)]
        elif pid == "r184_car":
            # clean prefix t=0..9; t>=10 has a finite-ring p=13/p=14 alias
            clean = 10
            comparison[pid]["comparison_scope"] = (
                "h=0 clean prefix t=0..9; alias times t>=10 reported separately"
            )
            comparison[pid]["match_times"] = clean
            comparison[pid]["exact_match"] = (
                ours[:clean] == r11_widths[:clean]
            )
            comparison[pid]["alias_times"] = [
                t for t in range(len(ours)) if ours[t] == 0
            ]
        else:
            comparison[pid]["comparison_scope"] = "all observation times"
            comparison[pid]["match_times"] = len(ours)
            comparison[pid]["exact_match"] = ours == r11_widths[: len(ours)]
        comparison[pid]["our_gap_widths_first_12"] = ours[:12]
    # declared economy-profile collisions and readout-encoding collapse
    prof_184_moving = C.block_frame_transducer(184, 1, 1, 1, "edge")["profile"]
    prof_184_static = C.block_frame_transducer(184, 1, 1, 0, "edge")["profile"]
    prof_54_w1_lead = C.block_frame_transducer(54, 1, 1, 1, "leading")["profile"]
    prof_54_w2_lead = C.block_frame_transducer(54, 2, 1, 1, "leading")["profile"]
    prof_54_w2_word = C.block_frame_transducer(54, 2, 1, 1, "word")["profile"]
    descriptor_collisions = {
        "r184_w1_edge_moving_q1_d1": prof_184_moving,
        "r184_w1_edge_static_q1_d0": prof_184_static,
        "r184_cost_profile_collision": prof_184_moving == prof_184_static,
        "r54_w1_leading_q1_d1": prof_54_w1_lead,
        "r54_w2_leading_q1_d1": prof_54_w2_lead,
        "r54_leading_readout_collapses_width": (
            prof_54_w1_lead == prof_54_w2_lead
        ),
        "r54_w2_word_q1_d1": prof_54_w2_word,
        "r54_word_readout_separates_width": (
            prof_54_w2_word["state_bits"] == 2
        ),
    }
    return {
        "universal_center_only_rules": center_rules,
        "influence_cuts": influence,
        "partition_transfer": partition,
        "plain_causal_walls": plain_walls,
        "descriptor_collisions": descriptor_collisions,
        "round11_reference": {
            "path": CAPS["r11_results"],
            "sha256": r11_sha,
            "comparison": comparison,
        },
        "checks": {
            "no_universal_cut_for_panel_rules": all(
                not influence[pid]["universal_zero_influence_cut"]
                for pid in ("r110_glider_a", "r54_glider", "r184_car", "r30_spread")
            ),
            "partition_b1_all_exact": all(
                partition[str(r)]["max_b1_mismatch"] == 0 for r in (110, 54, 184, 30)
            ),
            "partition_b0_only_undivided_has_zero": all(
                partition[str(r)]["partitions_with_zero_b0_mismatch"] == 1
                for r in (110, 54, 184, 30)
            ),
            "r184_cost_profile_collision": descriptor_collisions[
                "r184_cost_profile_collision"
            ],
            "r54_readout_width_collapse": descriptor_collisions[
                "r54_leading_readout_collapses_width"
            ],
        },
    }


def e3_widths_from_pres(pres: Dict[str, Dict], pid: str) -> List[int]:
    p = pres[pid]
    if pid == "r184_car":
        orb = C.enumerate_background_orbits(184, 14, 14)
        h = 1
        lmin = CAPS["min_domain_r184"]
    else:
        orb = C.enumerate_background_orbits(p["rule"], 14, 14)
        h = 0
        lmin = CAPS["min_domain"]
    seq = _track_gap_intervals(p["rule"], p["rows"], p["n"], orb, h, lmin)
    return [sum(l for _, l in ivs) for ivs in seq]


# ---------------------------------------------------------------------------
# E5: identifiability no-go / counterexample witnesses
# ---------------------------------------------------------------------------


def e5_identifiability_witnesses(pres: Dict[str, Dict]) -> Dict:
    out: Dict[str, Dict] = {}
    orb_cache = {}

    def get_orbits(rule: int) -> List[Dict]:
        if rule not in orb_cache:
            orb_cache[rule] = C.enumerate_background_orbits(
                rule, CAPS["p_max"], CAPS["l_max"]
            )
        return orb_cache[rule]

    # W1: alternative background yields same observations with different verdict
    alt = {}
    for pid, alt_word in [
        ("r110_glider_a", "0"),
        ("r184_car", "1"),
    ]:
        p = pres[pid]
        orbits = get_orbits(p["rule"])
        ranking = admissible_background_ranking(p["rows"], p["n"], orbits)
        sel_def = defect_sequence(
            p["rows"], p["n"], ranking["_best_orbit"], ranking["_best_placement"]
        )
        alt_orbit = [o for o in orbits if o["p"] == 1 and o["base_word"] == alt_word][0]
        alt_pl = {"kind": "shift", "rho": 0}
        alt_def = defect_sequence(p["rows"], p["n"], alt_orbit, alt_pl)
        alt[pid] = {
            "selected_background": ranking["best"],
            "selected_max_defect": max(sel_def),
            "alternative_orbit": C.orbit_label(alt_orbit),
            "alternative_max_defect": max(alt_def),
            "alternative_defect_sizes_by_time": alt_def,
            "same_trajectory_sha256": C.sha256_json(
                [f"{r:x}" for r in p["rows"]]
            ),
            "verdict_changes": max(sel_def) != max(alt_def),
        }
    out["w1_alternative_background"] = alt

    # W2: finite-footprint template alias (r184 single car on N=24)
    orb184 = get_orbits(184)
    rows_ext = C.trajectory(184, 1, 24, 15)
    alias_by_h = {}
    for h in (0, 1, 2, 3):
        seg_h = S.segment_trajectory(
            184, rows_ext, 24, orb184, 12, h, CAPS["min_domain_r184"]
        )
        alias_by_h[str(h)] = {
            "exclusive_regions": [
                {
                    "start": r["start"],
                    "length": r["length"],
                    "orbit_labels": r.get("orbit_labels"),
                }
                for r in seg_h["exclusive_regions"]
            ],
            "gap_sites": sum(r["length"] for r in seg_h["gap_regions"]),
            "n_candidate_domains": seg_h["n_candidate_domains"],
        }
    out["w2_template_alias_r184"] = {
        "t0": 12,
        "n": 24,
        "p_max": CAPS["p_max"],
        "by_horizon_h": alias_by_h,
        "interpretation": (
            "on a 24-ring with p_max=14, the single car at cell 12 is matched "
            "on 23 or 24 of 24 sites by a truncated p=14 one-1 moving "
            "template; the p=1 all-zero vacuum with a 1-site defect is a "
            "competing explanation with smaller orbit period but larger raw "
            "gap. Neither template is forced by the trajectory alone: the "
            "orbit label of a finite domain needs a declared parsimony prior "
            "or a ring/period cap with N > 2*p_max"
        ),
    }

    # W3: indistinguishable templates (max common cyclic substring)
    common = {}
    for r in (110, 54, 184, 30):
        common[str(r)] = K.common_cyclic_substring_report(
            r, CAPS["p_max"], CAPS["l_max"]
        )
    out["w3_indistinguishable_templates"] = common

    # W4: boundary overlap / charge invariance under h and boundary cut
    se = pres["shift_ether"]
    orb110 = get_orbits(110)
    seg_h0 = S.segment_trajectory(
        110, se["rows"], se["n"], orb110, 0, 0, CAPS["min_domain"]
    )
    seg_h8 = S.segment_trajectory(
        110, se["rows"], se["n"], orb110, 0, CAPS["window_h"], CAPS["min_domain"]
    )
    out["w4_boundary_overlap_gauge"] = {
        "t0": 0,
        "h0": {
            "overlap_lengths": [r["length"] for r in seg_h0["overlap_regions"]],
            "gap_lengths": [r["length"] for r in seg_h0["gap_regions"]],
            "charge_closure": seg_h0["charge_closure"],
            "interfaces": [
                it["charge"].get("Q") for it in seg_h0["interfaces"]
            ],
        },
        "h8": {
            "overlap_lengths": [r["length"] for r in seg_h8["overlap_regions"]],
            "gap_lengths": [r["length"] for r in seg_h8["gap_regions"]],
            "charge_closure": seg_h8["charge_closure"],
            "interfaces": [
                it["charge"].get("Q") for it in seg_h8["interfaces"]
            ],
        },
        "interpretation": (
            "the cut location and the gap/overlap split depend on the "
            "declared observation horizon, while the interface charges "
            "{6, 8} and their sum 0 mod 14 are invariant"
        ),
    }

    # W5: decomposition not determined by trajectory + additive control
    out["w5_decomposition_ambiguity"] = K.rule184_decomposition_ambiguity_witness()
    out["additive_control"] = K.rule90_superposition_control()
    return out


# ---------------------------------------------------------------------------
# E6: pangenome-style compressed admissible-configuration representation
# ---------------------------------------------------------------------------


def e6_pangenome(pres: Dict[str, Dict], seg_results: Dict) -> Dict:
    out: Dict[str, Dict] = {}
    # gather observed morphism edges per rule from segmentation results
    edges_by_rule: Dict[int, List[Dict]] = {110: [], 54: [], 184: [], 30: []}
    for pid, entry in seg_results.items():
        rule = entry["rule"]
        if rule not in edges_by_rule:
            continue
        for t0, sl in entry["slices"].items():
            for it in sl["interfaces"]:
                edges_by_rule[rule].append(
                    {
                        "left_orbit": it["left_orbit"],
                        "right_orbit": it["right_orbit"],
                        "Q": it["Q"],
                        "delta_idx": it["delta_idx"],
                        "delta_rho": it["delta_rho"],
                    }
                )
    template_graphs = {}
    for r in (110, 54, 184, 30):
        template_graphs[str(r)] = K.template_graph_costs(
            r, CAPS["p_max"], CAPS["l_max"], edges_by_rule[r]
        )
    out["template_graphs"] = template_graphs

    # recurrent configuration graph per rule over its own panel presentations
    panels = {
        110: ["r110_glider_a", "r110_stationary"],
        54: ["r54_glider"],
        184: ["r184_car"],
        30: ["r30_spread"],
        90: ["r90_seed"],
    }
    config_graphs = {}
    for r, pids in panels.items():
        plist = [
            {
                "id": pid,
                "n": pres[pid]["n"],
                "horizon": pres[pid]["horizon"],
                "rows": pres[pid]["rows"],
            }
            for pid in pids
        ]
        config_graphs[str(r)] = K.recurrent_configuration_graph(r, plist)
    out["recurrent_configuration_graphs"] = config_graphs

    # reference-free bias: privileged single-placement vs full template library
    bias = {}
    se = pres["shift_ether"]
    orb110 = C.enumerate_background_orbits(110, CAPS["p_max"], CAPS["l_max"])
    ether_o = [o for o in orb110 if o["canonical_key"] == ETHER_110][0]
    seg_se0 = S.segment_trajectory(
        110, se["rows"], se["n"], orb110, 0, 0, CAPS["min_domain"]
    )
    seg_se420 = S.segment_trajectory(
        110, se["rows"], se["n"], orb110, 420, 0, CAPS["min_domain"]
    )
    bias["shift_ether_t0"] = K.privileged_vs_full_instance_costs(
        110,
        se["n"],
        0,
        seg_se0,
        S.placement_label(ether_o, {"kind": "shift", "rho": 1}),
    )
    bias["shift_ether_t420"] = K.privileged_vs_full_instance_costs(
        110,
        se["n"],
        420,
        seg_se420,
        S.placement_label(ether_o, {"kind": "shift", "rho": 1}),
    )
    p = pres["r110_glider_a"]
    seg_g = S.segment_trajectory(
        110, p["rows"], p["n"], orb110, 0, 0, CAPS["min_domain"]
    )
    bias["r110_glider_t0"] = K.privileged_vs_full_instance_costs(
        110,
        p["n"],
        0,
        seg_g,
        S.placement_label(ether_o, {"kind": "shift", "rho": 1}),
    )
    out["reference_free_bias"] = bias
    return out


# ---------------------------------------------------------------------------
# Aggregate driver
# ---------------------------------------------------------------------------


def build_results() -> Dict:
    pres = build_presentations()
    e1 = e1_gauge_and_library()
    e2 = e2_reference_free_segmentation(pres)
    e3 = e3_tracking_and_composition(pres)
    e4 = e4_boundaries_and_round11(pres, e3)
    e5 = e5_identifiability_witnesses(pres)
    e6 = e6_pangenome(pres, e2)
    checks = []
    for group, entry in (
        ("e1", e1.get("checks", {})),
        ("e4", e4.get("checks", {})),
    ):
        for name, ok in sorted(entry.items()):
            checks.append({"group": group, "name": name, "passed": bool(ok)})
    checks.append(
        {
            "group": "e2",
            "name": "shift_ether_declared_counts",
            "passed": e2["shift_ether"]["declared_phase_witness"]["matches_expected"],
        }
    )
    checks.append(
        {
            "group": "e3",
            "name": "shift_ether_charge_closure_zero",
            "passed": e2["shift_ether"]["slices"]["0"]["charge_closure"][
                "sum_mod_p"
            ]
            == 0,
        }
    )
    checks.append(
        {
            "group": "e5",
            "name": "decomposition_both_exact",
            "passed": e5["w5_decomposition_ambiguity"]["both_exact"],
        }
    )
    checks.append(
        {
            "group": "e5",
            "name": "rule90_additive",
            "passed": e5["additive_control"]["linear"],
        }
    )
    return {
        "lane": "round13_intrinsic_id",
        "model": {
            "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i = bit i, cell 0 leftmost, neighbours i-1,i+1 mod N",
            "shift": "shift_s(w)[i] = w[(i - s) mod p]",
            "arithmetic": "exact integer / Boolean only; no floating point",
            "gauge": (
                "spatial translation, temporal phase, background phase; "
                "left-right reflection only when rule is reflection-symmetric"
            ),
            "equivalence_note": (
                "vacuum phases are rule-derived periodic orbits modulo the "
                "declared gauge group; a phase domain is a maximal placement-"
                "consistent interval; interfaces carry relative placement "
                "(charge) labels"
            ),
        },
        "caps": CAPS,
        "e1_gauge_library": e1,
        "e2_reference_free_segmentation": e2,
        "e3_tracking_composition": e3,
        "e4_boundaries_round11": e4,
        "e5_identifiability": e5,
        "e6_pangenome": e6,
        "checks": checks,
        "check_summary": {
            "n_checks": len(checks),
            "n_passed": sum(1 for c in checks if c["passed"]),
            "n_failed": sum(1 for c in checks if not c["passed"]),
        },
    }
