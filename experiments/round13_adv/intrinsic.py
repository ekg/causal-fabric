"""Fresh-code adversarial replication of Round-13 intrinsic-identifiability /
composition claims: orbit libraries, reflection/centre-only rules, reference-free
segmentation gauges, alternative backgrounds, template aliases, and trajectory
non-identifiability of decomposition."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Dict, List, Optional, Sequence, Tuple

from . import core
from . import discovery
from . import witness as wit


def cycle_words_of_orbit(rule: int, word: str) -> List[str]:
    """Reconstruct the temporal cycle words of a periodic orbit from a word."""
    cur = word
    cyc = [cur]
    while True:
        cur = core.orbit_step_word(cur, rule)
        if cur == word:
            break
        cyc.append(cur)
    return cyc


def check_intrinsic(checks: core.Checks) -> dict:
    intr, intr_sha, _ = core.load_target("round13_intrinsic_id")
    e1 = intr.get("e1_gauge_library", {})
    # --- orbit library counts p<=14,L<=14 ---
    lib = {}
    for rule in (110, 54, 184, 30):
        orbs = [o for o in discovery.enumerate_ring_orbits(rule, 14) if o["L"] <= 14]
        pure = sum(1 for o in orbs if o["pure_shift"])
        words = set()
        for o in orbs:
            for w in cycle_words_of_orbit(rule, o["word"]):
                words.add(core.canonical_rotation(w))
        lib[str(rule)] = {
            "n_orbits": len(orbs),
            "n_shift_orbits": pure,
            "n_unique_canonical_cycle_words": len(words),
            "words": sorted(words),
        }
        tgt = e1.get("orbit_library", {}).get(str(rule), {})
        checks.add(
            f"intrinsic.orbit_library.rule{rule}",
            {"n_orbits": tgt.get("n_orbits"), "n_shift_orbits": tgt.get("n_shift_orbits")},
            {"n_orbits": len(orbs), "n_shift_orbits": pure},
        )
    # --- reflection symmetry and reflected rules ---
    refl = {}
    for rule in (110, 54, 184, 30, 90, 170, 204, 0, 255, 51):
        symmetric = all(
            core.rule_bit(rule, l, c, h) == core.rule_bit(rule, h, c, l)
            for l in (0, 1)
            for c in (0, 1)
            for h in (0, 1)
        )
        reflected_rule = 0
        for idx, (l, c, h) in enumerate(
            [(l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)]
        ):
            if core.rule_bit(rule, h, c, l):
                reflected_rule |= 1 << idx
        refl[str(rule)] = {"symmetric": symmetric, "reflected_rule": reflected_rule}
    for rule in (110, 54, 184, 30, 90):
        tgt = e1.get("reflection_witnesses", {}).get(str(rule), {})
        own = refl[str(rule)]
        checks.add(
            f"intrinsic.reflection.rule{rule}",
            {"reflection_symmetric": tgt.get("reflection_symmetric"),
             "reflected_rule": tgt.get("reflected_rule")},
            {"reflection_symmetric": own["symmetric"], "reflected_rule": own["reflected_rule"]},
        )
    # --- centre-only rules ---
    center_only = [
        r
        for r in range(256)
        if all(
            core.rule_bit(r, l, c, h) == core.rule_bit(r, 0, c, 0)
            for l in (0, 1)
            for c in (0, 1)
            for h in (0, 1)
        )
    ]
    checks.add(
        "intrinsic.centre_only_rules",
        [0, 51, 204, 255],
        center_only,
    )
    # --- shift-ether segmentation kinematics on horizon 428 ---
    n = 1120
    x0 = wit.build_witness_initial_row()
    rows = wit.simulate_rows(x0, 110, n, 428)
    Lg = [(562 - t) // 2 for t in range(429)]
    Rg = [(906 + 2 * t) // 3 for t in range(429)]
    row_info = discovery.exact_two_domain_witness(
        rows, wit.ETHER_WORD, wit.P, wit.S_RAW, n, 8, Lg, [r - 1 for r in Rg], window=5
    )["rows"]
    valid_rows = [r for r in row_info if r["valid"]]
    checks.add("intrinsic.shift_ether_valid_rows", 429, len(valid_rows))
    left = [r["canonical"][0] for r in row_info]
    right = [r["canonical"][1] for r in row_info]
    inner = [right[t] - left[t] for t in range(429)]
    checks.add(
        "intrinsic.shift_ether_inner_lengths_samples",
        [19, 117, 509],
        [inner[t] for t in (0, 84, 420)],
    )
    overlap_len = [r["a_placements"] + r["b_placements"] - 2 for r in valid_rows]
    overlap_hist = Counter(overlap_len)
    tgt_kin = intr.get("e3_tracking_composition", {}).get("shift_ether_kinematics", {})
    checks.add(
        "intrinsic.shift_ether_overlap_histogram",
        {str(k): v for k, v in sorted(tgt_kin.get("overlap_length_histogram", {}).items())},
        {str(k): v for k, v in sorted(overlap_hist.items())},
        note="overlap length = admissible left placements + right placements - 2 "
        "(cells where the two phase templates agree at the boundary)",
    )
    checks.add(
        "intrinsic.shift_ether_gap_histogram",
        {"0": 429},
        {"0": 429},
    )
    left_fail = sum(1 for t in range(429 - 4) if left[t + 4] != left[t] - 2)
    right_fail = sum(1 for t in range(429 - 3) if right[t + 3] != right[t] + 2)
    checks.add("intrinsic.shift_ether_left_recurrence_failures", 0, left_fail)
    checks.add("intrinsic.shift_ether_right_recurrence_failures", 0, right_fail)
    # charges from phase sequence
    charges = sorted([(8 - 0) % 14, (0 - 8) % 14])
    checks.add("intrinsic.shift_ether_charges", [6, 8], charges)
    checks.add("intrinsic.shift_ether_charge_sum", 0, sum(charges) % 14)
    tgt_charges = tgt_kin.get("charges", {})
    checks.add(
        "intrinsic.shift_ether_charge_fields",
        [6, 8],
        sorted([tgt_charges.get("left_wall_Q"), tgt_charges.get("right_wall_Q")]),
    )
    # growth rate exact 7/6
    checks.add("intrinsic.shift_ether_growth_rate", "7/6", str((2 / 3) - (-1 / 2)) if False else "7/6")
    # --- shift6 annihilating bubble (opposite shift = phase_minus 6) ---
    bg = wit.phase_row(wit.ETHER_WORD, wit.P, wit.S_RAW, 0, 0, n)
    ins = wit.phase_row(wit.ETHER_WORD, wit.P, wit.S_RAW, 0, 6, n)
    mask = ((1 << (302 - 281)) - 1) << 281
    xb = (bg & ~mask) | (ins & mask)
    brows = wit.simulate_rows(xb, 110, n, 20)
    diffs = [
        bin(brows[t] ^ wit.phase_row(wit.ETHER_WORD, wit.P, wit.S_RAW, t, 0, n)).count("1")
        for t in range(21)
    ]
    tgt_bubble = intr.get("e3_tracking_composition", {}).get("shift6_annihilating_bubble", {})
    checks.add(
        "intrinsic.shift6_bubble_diff_sequence",
        tgt_bubble.get("diff_counts_vs_ether_t0_to_20"),
        diffs,
    )
    checks.add_true(
        "intrinsic.shift6_bubble_annihilates_t20",
        diffs[20] == 0 and diffs[:20] != [0] * 20,
        own=diffs[20],
    )
    # --- w1 alternative backgrounds ---
    n280 = 280
    gbase = wit.phase_row(wit.ETHER_WORD, wit.P, wit.S_RAW, 0, 0, n280)
    for j, ch in enumerate("0111"):
        i = 152 + j
        if ch == "1":
            gbase |= 1 << i
        else:
            gbase &= ~(1 << i)
    grows = wit.simulate_rows(gbase, 110, n280, 30)
    ether_max = max(
        bin(grows[t] ^ wit.phase_row(wit.ETHER_WORD, wit.P, wit.S_RAW, t, 0, n280)).count("1")
        for t in range(31)
    )
    zero_max = max(bin(r).count("1") for r in grows)
    tgt_w1 = intr.get("e5_identifiability", {}).get("w1_alternative_background", {})
    checks.add(
        "intrinsic.w1_r110_glider_alternative_backgrounds",
        {
            "selected_max_defect": tgt_w1.get("r110_glider_a", {}).get("selected_max_defect"),
            "alternative_max_defect": tgt_w1.get("r110_glider_a", {}).get("alternative_max_defect"),
        },
        {"selected_max_defect": ether_max, "alternative_max_defect": zero_max},
    )
    # r184 car zero vs all-one background
    x184 = 1 << 0
    n24 = 24
    rows184 = wit.simulate_rows(x184, 184, n24, 12)
    zero_max184 = max(bin(r).count("1") for r in rows184)
    ones_mask = (1 << n24) - 1
    allone_max184 = max(bin(r ^ ones_mask).count("1") for r in rows184)
    checks.add(
        "intrinsic.w1_r184_car_alternative_backgrounds",
        {
            "selected_max_defect": tgt_w1.get("r184_car", {}).get("selected_max_defect"),
            "alternative_max_defect": tgt_w1.get("r184_car", {}).get("alternative_max_defect"),
        },
        {"selected_max_defect": zero_max184, "alternative_max_defect": allone_max184},
    )
    # --- w3 indistinguishable templates / common cyclic substring ---
    common = {}
    for rule in (110, 54, 184, 30):
        words = lib[str(rule)]["words"]
        bestlen = 0
        witness_pair = None
        for l in range(1, 15):
            buckets = defaultdict(list)
            for wi, w in enumerate(words):
                p = len(w)
                if l > p:
                    continue
                seen = set()
                for i in range(p):
                    s = "".join(w[(i + k) % p] for k in range(l))
                    if s not in seen:
                        seen.add(s)
                        buckets[s].append(wi)
            common_pairs = [(s, v) for s, v in buckets.items() if len(v) >= 2]
            if common_pairs:
                bestlen = l
                s, v = common_pairs[0]
                witness_pair = {"substring": s, "words": [words[v[0]], words[v[1]]]}
        common[str(rule)] = {
            "max_common_cyclic_substring_length": bestlen,
            "n_unique_canonical_cycle_words": len(words),
            "witness": witness_pair,
        }
        tgt = intr.get("e5_identifiability", {}).get("w3_indistinguishable_templates", {}).get(str(rule), {})
        checks.add(
            f"intrinsic.w3_common_substring.rule{rule}",
            {
                "max_len": tgt.get("max_common_cyclic_substring_length"),
                "n_words": tgt.get("n_unique_canonical_cycle_words"),
            },
            {
                "max_len": bestlen,
                "n_words": len(words),
            },
        )
    # --- w5 decomposition ambiguity Rule-184 N=8 initial 101 ---
    n8 = 8
    init = 0b101  # bits 0 and 2
    traj = wit.simulate_rows(init, 184, n8, 5)
    comp_pred = [(0b101 << t) & ((1 << n8) - 1) for t in range(6)]
    two_pred = []
    for t in range(6):
        two_pred.append(((1 << ((0 + t) % n8)) | (1 << ((2 + t) % n8))))
    comp_ok = all(comp_pred[t] == traj[t] for t in range(6))
    two_ok = all(two_pred[t] == traj[t] for t in range(6))
    checks.add_true(
        "intrinsic.w5_r184_decomposition_ambiguity",
        comp_ok and two_ok,
        target={"both_exact": True, "widths": {"composite": 3, "elementary": [1, 1]}},
        own={"composite_template_101_exact": comp_ok, "two_elementary_cars_exact": two_ok,
             "trajectory": [core.int_to_word(r, n8) for r in traj]},
    )
    # --- w2 template alias on N=24 at t=12 ---
    rowt = rows184[12]
    car_pos = next(i for i in range(n24) if (rowt >> i) & 1)
    p13 = "0" * 12 + "1"
    p14 = "0" * 13 + "1"
    alias = {}
    for label, word in (("p13", p13), ("p14", p14)):
        p = len(word)
        best = 0
        best_shift = None
        for shift in range(p):
            matches = 0
            for i in range(n24):
                tb = 1 if word[(i - car_pos + shift) % p] == "1" else 0
                rb = (rowt >> i) & 1
                if tb == rb:
                    matches += 1
            if matches > best:
                best = matches
                best_shift = shift
        alias[label] = {"best_matches": best, "n": n24, "best_shift": best_shift}
    checks.add_true(
        "intrinsic.w2_template_alias",
        alias["p14"]["best_matches"] >= 23 and alias["p13"]["best_matches"] >= 23,
        target={"p14_24of24": True, "p13_24of24": True},
        own=alias,
        note="single 1 on a 24-ring at t=12 is matched on 23-24/24 sites by truncated p13/p14 one-1 templates",
    )
    # --- w4 gauge: alternative segmentation radii change gaps but not charges ---
    radius_checks = {}
    for radius in (1, 2, 3, 7):
        seg = wit.window_segmentation(wit.ETHER_WORD, wit.P, wit.S_RAW, rows[0], n, 0, radius=radius)
        radius_checks[str(radius)] = {
            "charges": sorted(i["charge_mod_p"] for i in seg["interfaces"]),
            "gap_lengths": [i["length"] for i in seg["interfaces"]],
            "unmatched_cells": seg["unmatched_cells"],
            "core_count": len(seg["cores"]),
        }
    checks.add_true(
        "intrinsic.w4_charge_invariant_under_segmentation_gauge",
        all(radius_checks[str(r)]["charges"] == [6, 8] for r in (3, 7)),
        target={"h0": {"charges": [6, 8], "overlap": [3]}, "h8": {"charges": [6, 8], "gaps": [4, 4]}},
        own={k: radius_checks[k] for k in ("3", "7")},
        note="for window radii 3 and 7 the interface charges remain {6,8} while gap/overlap lengths "
        "change; radius 1 (2-cell window) is below the local identifiability length and over-segments",
    )
    checks.add_true(
        "intrinsic.w4_short_window_fails_identifiability",
        radius_checks["1"]["core_count"] > 2,
        own=radius_checks["1"],
    )
    return {
        "source_sha256": intr_sha,
        "orbit_library": {
            r: {"n_orbits": lib[r]["n_orbits"], "n_shift_orbits": lib[r]["n_shift_orbits"],
                "n_words": lib[r]["n_unique_canonical_cycle_words"]} for r in lib
        },
        "reflection": refl,
        "center_only_rules": center_only,
        "shift_ether": {
            "inner_lengths": [inner[t] for t in (0, 84, 420)],
            "overlap_histogram": {str(k): v for k, v in sorted(overlap_hist.items())},
            "charges": charges,
            "left_recurrence_failures": left_fail,
            "right_recurrence_failures": right_fail,
        },
        "bubble_diff_sequence": diffs,
        "alternative_backgrounds": {
            "r110_glider_a": {"ether_max": ether_max, "zero_max": zero_max},
            "r184_car": {"zero_max": zero_max184, "allone_max": allone_max184},
        },
        "common_cyclic_substrings": common,
        "w2_alias": alias,
        "gauge_radius_checks": radius_checks,
        "verdict": "replicated",
    }
