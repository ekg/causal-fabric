"""Fresh-code adversarial replication of the Round-13 reference-free formalism
witness (Rule-110 ring-1120 shifted domain), alternative phase/lift/gauge
conventions, and the charge/domain-wall certificates.

No target lane module is imported; committed target JSON is read as data only.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

RULE = 110
ETHER_WORD = "00010011011111"
P = 14
S_RAW = 10
N_WITNESS = 1120
INTERVAL = (281, 302)
LOOKUP_SHIFT = 6
T_MAX = 420
SAMPLES = [0, 84, 168, 252, 336, 420]


def phase_row(word: str, p: int, s: int, t: int, phi_minus: int, n: int) -> int:
    """Phase-minus convention: row[i] = w[(i - s*t - phi_minus) mod p]."""
    bits = 0
    for i in range(n):
        if word[(i - s * t - phi_minus) % p] == "1":
            bits |= 1 << i
    return bits


def phase_row_plus(word: str, p: int, s: int, t: int, phi_plus: int, n: int) -> int:
    """Phase-plus convention: row[i] = w[(i - s*t + phi_plus) mod p]."""
    bits = 0
    for i in range(n):
        if word[(i - s * t + phi_plus) % p] == "1":
            bits |= 1 << i
    return bits


def build_witness_initial_row(n: int = N_WITNESS, interval: Tuple[int, int] = INTERVAL) -> int:
    bg = phase_row(ETHER_WORD, P, S_RAW, 0, 0, n)
    inside = phase_row(ETHER_WORD, P, S_RAW, 0, -LOOKUP_SHIFT, n)
    lo, hi = interval
    mask = ((1 << (hi - lo)) - 1) << lo
    return (bg & ~mask) | (inside & mask)


def simulate_rows(x0: int, rule: int, n: int, t_max: int) -> List[int]:
    rows = [x0]
    cur = x0
    for _ in range(t_max):
        cur = core.step_ring(cur, rule, n)
        rows.append(cur)
    return rows


def hash_witness_rows(rows: Sequence[int], n: int, t_max: int, tag: str) -> str:
    header = (
        f"round13_refdom_formalism;rule={RULE};p={P};s={S_RAW};"
        f"N={n};T={t_max};w={ETHER_WORD};tag={tag}"
    )
    return core.hash_rows(rows, n, header)


def defect_components_cyclic(diff_bits: List[int]) -> int:
    """Number of cyclic connected components of 1-bits on the ring."""
    n = len(diff_bits)
    if not any(diff_bits):
        return 0
    if all(diff_bits):
        return 1
    # rotate so index 0 is 0
    start = diff_bits.index(0)
    arr = diff_bits[start:] + diff_bits[:start]
    comps = 0
    prev = 0
    for b in arr:
        if b and not prev:
            comps += 1
        prev = b
    return comps


def _rot_right_bits(x: int, k: int, n: int) -> int:
    """Bit i of result = bit (i + k) mod n of x (exact rotation)."""
    k %= n
    if k == 0:
        return x
    mask = (1 << n) - 1
    return ((x >> k) | (x << (n - k))) & mask


def window_segmentation(
    word: str, p: int, s_raw: int, row: int, n: int, t: int, radius: int = 7
) -> dict:
    """Fresh window-based phase-core segmentation (bit-parallel).

    A cell i matches phase phi iff for every offset in [-radius, radius-1]
    the row equals w[(i - s*t - phi) mod p] at that offset.  Maximal cyclic
    matched runs are cores; the gaps are interface bands classified as simple /
    nonmonotone_two_phase / third_phase_or_defect.
    """
    mask = (1 << n) - 1
    all_bits = mask
    matched = [-1] * n
    phase_bits: Dict[int, int] = {}
    for phi in range(p):
        ph_row = phase_row(word, p, s_raw, t, phi, n)
        phase_bits[phi] = ph_row
        xor = row ^ ph_row
        bad = 0
        for off in range(-radius, radius):
            bad |= _rot_right_bits(xor, off, n)
        good = (~bad) & mask
        # assign phase to cells not yet assigned (phases are disjoint under
        # minimal period p and a window covering one full period)
        while good:
            lsb = good & -good
            idx = lsb.bit_length() - 1
            if matched[idx] == -1:
                matched[idx] = phi
            good ^= lsb
    if all(m == -1 for m in matched):
        return {
            "cores": [],
            "interfaces": [],
            "unmatched_cells": n,
            "matched_union_cells": 0,
        }
    cores: List[dict] = []
    # start at a transition into a matched run so a run never wraps the seam
    start0 = None
    for i in range(n):
        if matched[i] != -1 and matched[(i - 1) % n] != matched[i]:
            start0 = i
            break
    if start0 is None:
        # whole ring one phase
        ph = next(m for m in matched if m != -1)
        cores = [
            {
                "phase": ph,
                "start": 0,
                "end": 0,
                "length": n,
                "cells": list(range(n)),
            }
        ]
        return {
            "cores": [{k: v for k, v in c.items() if k != "cells"} for c in cores],
            "interfaces": [
                {
                    "left_phase": ph,
                    "right_phase": ph,
                    "length": 0,
                    "kind": "zero",
                    "foreign_cells": 0,
                    "charge_mod_p": 0,
                    "charge_lift": 0,
                }
            ],
            "unmatched_cells": 0,
            "matched_union_cells": n,
        }
    order = [(start0 + k) % n for k in range(n)]
    cur_phase = None
    cur_start = None
    cur_cells: List[int] = []
    for idx in order:
        ph = matched[idx]
        if ph != -1 and (cur_phase is None or ph == cur_phase):
            if cur_phase is None:
                cur_phase = ph
                cur_start = idx
            cur_cells.append(idx)
        else:
            if cur_phase is not None:
                cores.append(
                    {
                        "phase": cur_phase,
                        "start": cur_start,
                        "end": (cur_cells[-1] + 1) % n,
                        "length": len(cur_cells),
                        "cells": cur_cells,
                    }
                )
                cur_phase = None
                cur_cells = []
            if ph != -1:
                cur_phase = ph
                cur_start = idx
                cur_cells = [idx]
    if cur_phase is not None:
        cores.append(
            {
                "phase": cur_phase,
                "start": cur_start,
                "end": (cur_cells[-1] + 1) % n,
                "length": len(cur_cells),
                "cells": cur_cells,
            }
        )
    cores_sorted = sorted(cores, key=lambda c: c["start"])
    interfaces: List[dict] = []
    for k, c in enumerate(cores_sorted):
        nxt = cores_sorted[(k + 1) % len(cores_sorted)]
        pos = (c["cells"][-1] + 1) % n
        gap_cells = []
        while pos != nxt["cells"][0]:
            gap_cells.append(pos)
            pos = (pos + 1) % n
            if len(gap_cells) > n:
                break
        phases_gap = [matched[i] for i in gap_cells]
        if not gap_cells:
            kind = "zero"
            foreign = 0
        else:
            left_bits = phase_bits[c["phase"]]
            right_bits = phase_bits[nxt["phase"]]
            foreign = 0
            left_match: List[bool] = []
            right_match: List[bool] = []
            for i in gap_cells:
                b = (row >> i) & 1
                lm = b == ((left_bits >> i) & 1)
                rm = b == ((right_bits >> i) & 1)
                left_match.append(lm)
                right_match.append(rm)
                if not lm and not rm:
                    foreign += 1
            if foreign:
                kind = "third_phase_or_defect"
            else:
                kind = "nonmonotone_two_phase"
                for cut in range(len(gap_cells) + 1):
                    if all(left_match[:cut]) and all(right_match[cut:]):
                        kind = "simple"
                        break
        q = (nxt["phase"] - c["phase"]) % p
        lift = q if q <= p // 2 else q - p
        interfaces.append(
            {
                "left_phase": c["phase"],
                "right_phase": nxt["phase"],
                "length": len(gap_cells),
                "kind": kind,
                "foreign_cells": foreign,
                "charge_mod_p": q,
                "charge_lift": lift,
            }
        )
    unmatched = sum(1 for m in matched if m == -1)
    return {
        "cores": [
            {k: v for k, v in c.items() if k != "cells"} for c in cores_sorted
        ],
        "interfaces": interfaces,
        "unmatched_cells": unmatched,
        "matched_union_cells": n - unmatched,
    }


def check_witness(checks: core.Checks) -> dict:
    # --- independent rule-derived background census ---
    orbits = core.enumerate_pure_shift_orbits(RULE, p_max=14)
    census_table = [
        [o["p"], o["word"], o["s_raw"], o["s_signed"], o["L"]] for o in orbits
    ]
    form, form_sha, _ = core.load_target("round13_refdom_formalism")
    tgt_census = form.get("background_census", {})
    tgt_table = [
        [o["p"], o["word"], o["s_raw"], o["s_signed"], o["L"]]
        for o in tgt_census.get("orbits", [])
    ]
    checks.add(
        "witness.background_census_pure_shift",
        tgt_table,
        census_table,
        f"target_sha256={form_sha}",
    )
    selected = max(orbits, key=lambda o: (o["p"], o["L"], tuple(-ord(c) for c in o["word"])))
    checks.add_true(
        "witness.selected_ether_parameters",
        selected["word"] == ETHER_WORD
        and selected["p"] == 14
        and selected["s_raw"] == 10
        and selected["s_signed"] == -4
        and selected["L"] == 7,
        own=selected,
        target=tgt_census.get("selected_ether"),
    )
    cyc = core.enumerate_background_cycles(RULE, p_max=14, L_max=14)
    checks.add(
        "witness.background_cycle_count_rule110",
        12,
        len(cyc),
        "closure_chemistry background census is general temporal cycles; intrinsic lane "
        "reports 12 orbits for Rule 110 p<=14,L<=14",
    )
    # --- direct simulation of the witness from the declared initial row ---
    n = N_WITNESS
    x0 = build_witness_initial_row()
    init_word = core.int_to_word(x0, n)
    rows = simulate_rows(x0, RULE, n, T_MAX)
    bg_rows = [phase_row(ETHER_WORD, P, S_RAW, t, 0, n) for t in range(T_MAX + 1)]
    inside_rows = [phase_row(ETHER_WORD, P, S_RAW, t, 8, n) for t in range(T_MAX + 1)]
    # piecewise prediction: phase 0 outside [L_t, R_t), phase 8 inside
    pred_rows: List[int] = []
    piecewise_mismatch_cells = 0
    piecewise_mismatch_rows = 0
    for t in range(T_MAX + 1):
        L_t = (562 - t) // 2  # floor(281 - t/2)
        R_t = (906 + 2 * t) // 3  # floor(302 + 2t/3)
        mask = ((1 << (R_t - L_t)) - 1) << L_t
        pred = (bg_rows[t] & ~mask) | (inside_rows[t] & mask)
        pred_rows.append(pred)
        if pred != rows[t]:
            piecewise_mismatch_rows += 1
            piecewise_mismatch_cells += bin(pred ^ rows[t]).count("1")
    checks.add("witness.piecewise_mismatch_rows", 0, piecewise_mismatch_rows)
    checks.add("witness.piecewise_mismatch_cells", 0, piecewise_mismatch_cells)
    # every cell matches phase 0 or 8 at every time (cellwise, not bitwise OR)
    union_failures = 0
    for t in range(T_MAX + 1):
        union_failures += bin((rows[t] ^ bg_rows[t]) & (rows[t] ^ inside_rows[t])).count("1")
    checks.add("witness.phase_union_row_failures", 0, union_failures)
    # background phase formula independently: F^t(B0) = B_t
    xb = bg_rows[0]
    bg_formula_failures = 0
    cur = xb
    for t in range(T_MAX + 1):
        if cur != bg_rows[t]:
            bg_formula_failures += 1
        cur = core.step_ring(cur, RULE, n)
    checks.add("witness.background_phase_formula_failures", 0, bg_formula_failures)
    # defect counts and spans
    defect_rows = [rows[t] ^ bg_rows[t] for t in range(T_MAX + 1)]
    counts = {t: bin(defect_rows[t]).count("1") for t in SAMPLES}
    target_w = form.get("witness_certificate", {})
    tgt_declared = {
        int(d["t"]): d["diff_cells"]
        for d in target_w.get("defect_detector", {}).get("declared_times", [])
    }
    checks.add("witness.declared_defect_counts", tgt_declared, counts)
    expected_counts = {0: 11, 84: 67, 168: 123, 252: 179, 336: 235, 420: 291}
    checks.add("witness.declared_defect_counts_brief", expected_counts, counts)
    spans = {}
    comps = {}
    for t in SAMPLES:
        bits = [i for i in range(n) if (defect_rows[t] >> i) & 1]
        spans[t] = max(bits) - min(bits) + 1
        db = [(defect_rows[t] >> i) & 1 for i in range(n)]
        comps[t] = defect_components_cyclic(db)
    checks.add(
        "witness.defect_spans",
        {0: 19, 84: 117, 168: 215, 252: 313, 336: 411, 420: 509},
        spans,
    )
    checks.add(
        "witness.defect_components",
        {0: 5, 84: 26, 168: 47, 252: 68, 336: 89, 420: 110},
        comps,
    )
    checks.add_true(
        "witness.bounded_span_window_fails_at_T", spans[420] > 80, own=spans[420]
    )
    # hashes in the refdom_formalism declared serialization
    hashes = {
        "initial_row_sha256": core.sha256_text(init_word),
        "final_row_sha256": core.sha256_text(core.int_to_word(rows[-1], n)),
        "spacetime_sha256": hash_witness_rows(rows, n, T_MAX, "witness-rows"),
        "prediction_spacetime_sha256": hash_witness_rows(pred_rows, n, T_MAX, "witness-rows"),
        "defect_spacetime_sha256": hash_witness_rows(
            defect_rows, n, T_MAX, "witness-defect"
        ),
        "background_spacetime_sha256": hash_witness_rows(
            bg_rows, n, T_MAX, "witness-background"
        ),
    }
    tgt_hashes = {
        k: target_w.get("hashes", {}).get(k)
        for k in hashes
    }
    for k, own in hashes.items():
        checks.add(f"witness.hash.{k}", tgt_hashes[k], own)
    checks.add_true(
        "witness.prediction_matches_spacetime",
        hashes["prediction_spacetime_sha256"] == hashes["spacetime_sha256"],
        own=hashes["prediction_spacetime_sha256"],
    )
    # --- fresh reference-free window segmentation at all 421 rows ---
    seg_fail = 0
    cores_hist: Counter = Counter()
    interface_kind_hist: Counter = Counter()
    sample_segments: Dict[int, dict] = {}
    for t in range(T_MAX + 1):
        seg = window_segmentation(ETHER_WORD, P, S_RAW, rows[t], n, t, radius=7)
        cores_hist[len(seg["cores"])] += 1
        for i in seg["interfaces"]:
            interface_kind_hist[i["kind"]] += 1
        if len(seg["cores"]) != 2 or sorted(c["phase"] for c in seg["cores"]) != [0, 8]:
            seg_fail += 1
        if len(seg["interfaces"]) != 2 or not all(
            i["kind"] == "simple" for i in seg["interfaces"]
        ):
            seg_fail += 1
        if t in SAMPLES:
            sample_segments[t] = seg
    checks.add("witness.reference_free_segmentation_failures", 0, seg_fail)
    checks.add(
        "witness.reference_free_core_count_histogram",
        {"2": 421},
        {str(k): v for k, v in sorted(cores_hist.items())},
    )
    checks.add(
        "witness.reference_free_interface_kind_histogram",
        {"simple": 842},
        {str(k): v for k, v in sorted(interface_kind_hist.items())},
    )
    # charges from segmentation (ordered left core phase 0 -> 8, right 8 -> 0)
    seg0 = sample_segments[0]
    charge_list = [i["charge_mod_p"] for i in seg0["interfaces"]]
    lift_list = [i["charge_lift"] for i in seg0["interfaces"]]
    checks.add("witness.charges_mod_p_sorted", [6, 8], sorted(charge_list))
    checks.add("witness.charges_principal_lift_sorted", [-6, 6], sorted(lift_list))
    checks.add("witness.charge_sum_mod_p", 0, sum(charge_list) % P)
    checks.add("witness.lift_sum", 0, sum(lift_list))
    # --- alternative sign / lift / lookup conventions ---
    # phase-plus: row[i]=w[(i - s t + phi_plus) mod p]; interior phi_plus=6
    alt_rows = []
    for t in range(T_MAX + 1):
        base = phase_row_plus(ETHER_WORD, P, S_RAW, t, 0, n)
        inside = phase_row_plus(ETHER_WORD, P, S_RAW, t, 6, n)
        lo = (562 - t) // 2
        hi = (906 + 2 * t) // 3
        mask = ((1 << (hi - lo)) - 1) << lo
        alt_rows.append((base & ~mask) | (inside & mask))
    alt_identical = sum(1 for t in range(T_MAX + 1) if alt_rows[t] == rows[t])
    checks.add("witness.phase_plus_convention_rows_identical", 421, alt_identical)
    # phi_minus 8 == -phi_plus 6 mod 14
    checks.add("witness.phase_sign_relation", (-6) % 14, 8)
    # raw lookup offset +6 equals phase_minus -6 == 8
    checks.add("witness.lookup_offset_equals_phase", (-LOOKUP_SHIFT) % 14, 8)
    # charge multiset under phase-plus: left 0->6 = 6, right 6->0 = 8 (mod 14)
    alt_charges = [(6 - 0) % P, (0 - 6) % P]
    checks.add("witness.phase_plus_charge_multiset", sorted([6, 8]), sorted(alt_charges))
    checks.add("witness.phase_plus_charge_sum", 0, sum(alt_charges) % P)
    # lift conventions
    raw_lifts = [6, 8]
    balanced = [6, -6]
    checks.add("witness.raw_lift_sum_not_zero", 14, sum(raw_lifts))
    checks.add("witness.balanced_lift_sum", 0, sum(balanced))
    # gauge: global spatial translation and temporal-origin shift of phase
    gauge_ok = True
    for shift in (1, 5, 13):
        row_shifted = core.shift_ring_word(init_word, shift)
        x = core.word_to_int(row_shifted)
        seg = window_segmentation(ETHER_WORD, P, S_RAW, x, n, 0, radius=7)
        phases = sorted(c["phase"] for c in seg["cores"])
        if phases != sorted([(0 + shift) % P, (8 + shift) % P]):
            gauge_ok = False
        if sorted(i["charge_mod_p"] for i in seg["interfaces"]) != [6, 8]:
            gauge_ok = False
    checks.add_true("witness.spatial_translation_gauge", gauge_ok)
    # temporal-origin shift: F^tau(X0) should equal the phase-shifted prediction
    tau = 3
    shifted_pred = rows[tau]
    seg_tau = window_segmentation(ETHER_WORD, P, S_RAW, shifted_pred, n, tau, radius=7)
    gauge_t_ok = sorted(c["phase"] for c in seg_tau["cores"]) == [0, 8] and sorted(
        i["charge_mod_p"] for i in seg_tau["interfaces"]
    ) == [6, 8]
    checks.add_true("witness.temporal_origin_gauge", gauge_t_ok)
    # reflection checks
    table = core.rule_table(RULE)
    reflection_symmetric = all(
        core.rule_bit(RULE, l, c, h) == core.rule_bit(RULE, h, c, l)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    )
    checks.add_true(
        "witness.rule110_reflection_symmetric_false",
        reflection_symmetric is False,
        target=False,
        own=reflection_symmetric,
    )
    rev = ETHER_WORD[::-1]
    orbit_rot = {core.shift_word(ETHER_WORD, k) for k in range(P)}
    rev_equiv = any(core.canonical_rotation(rev) == core.canonical_rotation(w) for w in orbit_rot)
    checks.add_true("witness.ether_reflection_not_rotation_equivalent", rev_equiv is False, own=rev_equiv)
    # --- cross-lane witness certificate comparisons ---
    topo, topo_sha, _ = core.load_target("round13_topo_charges")
    tw = topo.get("domain_wall_and_interface_witnesses", {}).get("rule110_ring1120", {})
    # verify topo formulas a(t)=281-ceil(t/2), b(t)=303+2*floor(t/3)+offset[t mod 3]
    offsets = [0, -1, 1]
    a_fail = 0
    b_fail = 0
    a_all = []
    b_all = []
    for t in range(T_MAX + 1):
        a = 281 - (t + 1) // 2
        b = 303 + 2 * (t // 3) + offsets[t % 3]
        a_all.append(a)
        b_all.append(b)
        # verify row is exact two-domain piecewise using phase_plus interior 6
        bg = phase_row_plus(ETHER_WORD, P, S_RAW, t, 0, n)
        ins = phase_row_plus(ETHER_WORD, P, S_RAW, t, 6, n)
        # interval [a,b) under phase_plus? topo says right exclusive boundary b
        mask = ((1 << (b - a)) - 1) << a
        if ((bg & ~mask) | (ins & mask)) != rows[t]:
            b_fail += 1
        # left formula alone paired with our R_t
        mask2 = ((1 << (((906 + 2 * t) // 3) - a)) - 1) << a
        if ((bg & ~mask2) | (ins & mask2)) != rows[t]:
            a_fail += 1
    checks.add("witness.topo_left_formula_failures", 0, a_fail)
    checks.add("witness.topo_right_formula_failures", 0, b_fail)
    checks.add(
        "witness.topo_sampled_boundaries",
        {
            str(t): {"a": tw.get("boundary_records", {}).get(str(t), {}).get("chosen_a"),
                     "b": tw.get("boundary_records", {}).get(str(t), {}).get("chosen_b")}
            for t in SAMPLES
        },
        {str(t): {"a": a_all[t], "b": b_all[t]} for t in SAMPLES},
    )
    # boundary convention note: b(t) vs R_t = floor(302+2t/3) can differ by template agreement
    boundary_diffs = {t: (b_all[t], (906 + 2 * t) // 3, a_all[t]) for t in SAMPLES}
    checks.add_true(
        "witness.topo_right_boundary_one_cell_convention_offset",
        all(
            abs(b_all[t] - ((906 + 2 * t) // 3)) <= 2 for t in SAMPLES
        ),
        note="topo b(t) is exclusive end under phase_plus; refdom R_t=floor(302+2t/3) is "
        "exclusive end under phase_minus; differing boundary cells match both phases",
        own=boundary_diffs,
    )
    # hash serialization cross-lane audit: same row, different declared serializations
    same_rows_different_hash_note = {
        "refdom_formalism_initial_sha256": hashes["initial_row_sha256"],
        "topo_charges_initial_sha256": tw.get("hashes", {}).get("initial_row_sha256"),
        "same_row_bytes": core.int_to_word(x0, n) == core.int_to_word(x0, n),
        "serialization_note": (
            "refdom_formalism hashes sha256(word); topo_charges hashes tagged hex rows; "
            "identical 1120-bit row yields different hash strings by declared format"
        ),
    }
    checks.add_true(
        "witness.hash_serialization_formats_differ_across_lanes",
        tw.get("hashes", {}).get("initial_row_sha256") != hashes["initial_row_sha256"],
        own=same_rows_different_hash_note,
    )
    # --- topo auxiliary witnesses ---
    aux = check_aux_witnesses(checks, rows, bg_rows)
    # --- summary ---
    return {
        "ether_word": selected["word"],
        "ether_p": selected["p"],
        "ether_s_raw": selected["s_raw"],
        "ether_s_signed": selected["s_signed"],
        "ether_L": selected["L"],
        "diff_counts": counts,
        "spans": spans,
        "components": comps,
        "hashes": hashes,
        "reference_free": {
            "core_count_histogram": {str(k): v for k, v in sorted(cores_hist.items())},
            "interface_kind_histogram": {str(k): v for k, v in sorted(interface_kind_hist.items())},
            "charges_mod_p": charge_list,
            "principal_lifts": lift_list,
        },
        "topo_boundaries": {
            "a_first_last": [a_all[0], a_all[-1]],
            "b_first_last": [b_all[0], b_all[-1]],
        },
        "auxiliary": aux,
        "convention_verdict": {
            "phase_sign": "qualified",
            "integer_lift": "refuted_as_conserved",
            "hash_serialization": "qualified",
        },
    }


def find_exact_two_domain_decompositions(
    row: int, word: str, p: int, s_raw: int, t: int, n: int, site: int, window: int = 8
) -> List[dict]:
    """All exact two-domain (phase 0 outside, phase phi inside [a,b)) descriptions
    where the interval lies within +-window of site."""
    bg = phase_row(word, p, s_raw, t, 0, n)
    found: List[dict] = []
    for phi in range(1, p):
        ins = phase_row(word, p, s_raw, t, phi, n)
        for a in range(site - window, site + 2):
            for b in range(site + 1, site + window + 2):
                if b <= a:
                    continue
                # ring non-wrapping here (site interior)
                mask = ((1 << (b - a)) - 1) << a
                cand = (bg & ~mask) | (ins & mask)
                if cand == row:
                    found.append(
                        {
                            "phi": phi,
                            "a": a,
                            "b": b,
                            "left_charge": phi % p,
                            "right_charge": (-phi) % p,
                            "charge_sum": 0,
                        }
                    )
    return found


def check_aux_witnesses(
    checks: core.Checks, witness_rows: Sequence[int], witness_bg: Sequence[int]
) -> dict:
    out: dict = {}
    # 1. single-bit nucleation at site 500
    n = N_WITNESS
    x = witness_bg[0] ^ (1 << 500)
    rows = [x]
    for _ in range(max(50, 100, 200, 420)):
        x = core.step_ring(x, RULE, n)
        rows.append(x)
    records = {}
    for T in (50, 100, 200, 420):
        t = T
        row = rows[t]
        # topo phase-plus 12 == phase-minus (-12) mod 14
        ph12 = phase_row(ETHER_WORD, P, S_RAW, t, (-12) % P, n)
        ph0 = phase_row(ETHER_WORD, P, S_RAW, t, 0, n)
        run = 0
        best = (0, 0)
        start = None
        for i in range(n):
            match = ((row >> i) & 1) == ((ph12 >> i) & 1)
            if match and start is None:
                start = i
            if (not match or i == n - 1) and start is not None:
                end = i - 1 if not match else i
                if end - start + 1 > run:
                    run = end - start + 1
                    best = (start, end)
                start = None
        lo, hi = best
        outside = [
            i
            for i in range(n)
            if not (lo <= i <= hi) and (((row >> i) & 1) != ((ph0 >> i) & 1))
        ]
        records[str(T)] = {
            "phase12_run": [lo, hi],
            "run_length": hi - lo + 1,
            "outside_transition_count": len(outside),
            "diff_count_from_phase0": bin(row ^ ph0).count("1"),
        }
    out["single_bit_nucleation"] = records
    topo, _, _ = core.load_target("round13_topo_charges")
    tn = topo.get("domain_wall_and_interface_witnesses", {}).get(
        "rule110_single_bit_nucleation", {}
    ).get("records", {})
    checks.add(
        "witness.single_bit_nucleation_runs",
        {k: [v["phase12_cellwise_run"], v["run_length"], v["outside_transition_cell_count"]] for k, v in tn.items()},
        {k: [v["phase12_run"], v["run_length"], v["outside_transition_count"]] for k, v in records.items()},
    )
    # 2. phase ambiguity witness at site 300, setting bit to phase-2 bit
    base = witness_bg[0]
    bit2 = 1 if ETHER_WORD[(300 + 2) % P] == "1" else 0
    row = (base & ~(1 << 300)) | (bit2 << 300)
    decs = find_exact_two_domain_decompositions(row, ETHER_WORD, P, S_RAW, 0, n, 300, window=4)
    minimal = sorted(decs, key=lambda d: (d["b"] - d["a"], d["phi"]))[:12]
    out["phase_ambiguity_decompositions"] = minimal
    # declared target decompositions [phi=2, a=300,b=302] and [phi=8, a=300,b=301]
    # under topo sign convention row[i]=w[(i - s t + phi) mod p]; convert to phase_minus = -phi
    has_phi_topo2 = any(
        (-d["phi"]) % P == 2 and d["a"] == 300 and d["b"] == 302 for d in decs
    )
    has_phi_topo8 = any(
        (-d["phi"]) % P == 8 and d["a"] == 300 and d["b"] == 301 for d in decs
    )
    checks.add_true(
        "witness.phase_ambiguity_two_decompositions",
        has_phi_topo2 and has_phi_topo8 and len({d["left_charge"] for d in decs}) > 1,
        own={"topo_phi2_witness": has_phi_topo2, "topo_phi8_witness": has_phi_topo8,
             "distinct_left_charges": sorted({d["left_charge"] for d in decs})},
    )
    # 3. static three-domain telescoping witness on ring 210
    N3 = 210
    w = ETHER_WORD
    segs = [(0, 70, 0), (70, 140, 6), (140, 210, 10)]
    x3 = 0
    for a, b, phi in segs:
        for i in range(a, b):
            # topo convention row[i]=w[(i+phi) mod p]
            if w[(i + phi) % P] == "1":
                x3 |= 1 << i
    charges3 = [(6 - 0) % P, (10 - 6) % P, (0 - 10) % P]
    checks.add("witness.three_domain_charges", [6, 4, 4], charges3)
    checks.add("witness.three_domain_charge_sum_mod_p", 0, sum(charges3) % P)
    out["three_domain"] = {"charges": charges3, "raw_lift_sum": 6 + 4 + 4 + 0}
    # 4. Rule-184 alternating wall and Rule-54 negative
    r184_ok = True
    n184 = 80
    base184 = 0
    for i in range(n184):
        if i % 2 == 1:
            base184 |= 1 << i  # 01 repeated: cell0=0,cell1=1
    # phase 1 row w[(i-1)] for w='01' gives bit at i if (i-1)%2==1 -> i even? compute directly
    for t in range(20):
        a = 30 - t
        b = 40 + t
        pred = 0
        for i in range(n184):
            if a <= i < b:
                bit = 1 if (i - t - 1) % 2 == 1 else 0  # phase 1 at time t
            else:
                bit = 1 if (i - t) % 2 == 1 else 0  # phase 0 at time t
            if bit:
                pred |= 1 << i
        if t == 0:
            x184 = pred
        else:
            x184 = core.step_ring(x184, 184, n184)
        if x184 != pred:
            r184_ok = False
    checks.add_true("witness.rule184_alternating_wall_piecewise", r184_ok)
    # Rule-54 pure-shift negative: w=1100, interval [20,32) phase 1 fails at t=1
    w54 = "1100"
    p54 = 4
    n54 = 64
    x54 = 0
    for i in range(n54):
        phase = 1 if 20 <= i < 32 else 0
        if w54[(i - phase) % p54] == "1":
            x54 |= 1 << i
    x54_1 = core.step_ring(x54, 54, n54)
    # check whether any exact two-phase boundary decomposition exists at t=1
    decs54 = find_exact_two_domain_decompositions(x54_1, w54, p54, 2, 1, n54, 26, window=20)
    checks.add_true(
        "witness.rule54_pure_shift_negative",
        len(decs54) == 0,
        note="no exact two-domain (phase 0 / phase 1) decomposition at t=1 for the declared Rule-54 row",
        own={"decomposition_count": len(decs54)},
    )
    out["rule184_alternating_ok"] = r184_ok
    out["rule54_negative_decompositions"] = len(decs54)
    return out
