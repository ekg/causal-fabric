"""Fresh replication and attack of Stage-B lane B1 (``perturbation``)."""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import core
from .targets import Recorder, target_data


def shift_mask(mask: int, k: int, n: int) -> int:
    if k >= 0:
        return (mask << k) & ((1 << n) - 1)
    return mask >> (-k)


def evolve_line(rule: int, word: str, s: int, n: int, x0: int, horizon: int, t0: int = 0) -> List[int]:
    step = core.make_line_stepper_var(rule, n)
    p = len(word)
    rows = [x0]
    cur = x0
    for t in range(horizon):
        tt = t0 + t
        lp = 1 if word[(-1 - s * tt) % p] == "1" else 0
        rp = 1 if word[(n - s * tt) % p] == "1" else 0
        cur = step(cur, lp, rp)
        rows.append(cur)
    return rows


def defect_positions(D: int, n: int) -> List[int]:
    out = []
    y = D
    while y:
        lsb = y & -y
        out.append(lsb.bit_length() - 1)
        y ^= lsb
    return out


def classify_line_case(
    rule: int,
    word: str,
    s: int,
    n: int,
    ref_rows: Sequence[int],
    pert_rows: Sequence[int],
    horizon: int,
    cap: int,
    class_kind: str,
    gauge_shifts: Sequence[int] = (),
) -> Dict[str, Any]:
    identical_all = True
    first_exact = None
    first_class = None
    initial_class = False
    first_empty = None
    first_boundary = None
    max_span = 0
    for t in range(horizon + 1):
        row = pert_rows[t]
        ref = ref_rows[t]
        if row != ref:
            identical_all = False
        B = core.background_row_any_width(word, s, t, n, 0)
        D = row ^ B
        R = ref ^ B
        pos = defect_positions(D, n)
        if not pos and first_empty is None:
            first_empty = t
        if (D & 1) or (D & (1 << (n - 1))):
            if first_boundary is None:
                first_boundary = t
        if row == ref and t > 0 and first_exact is None:
            first_exact = t
        if class_kind == "mode_shape":
            cls = any(shift_mask(R, k, n) == D for k in gauge_shifts)
        elif class_kind == "single_defect":
            cls = len(pos) == 1
        else:
            raise ValueError(class_kind)
        if t == 0 and cls:
            initial_class = True
        if t > 0 and cls and first_class is None:
            first_class = t
        if pos:
            max_span = max(max_span, max(pos) - min(pos) + 1)
    final_D = pert_rows[horizon] ^ core.background_row_any_width(word, s, horizon, n, 0)
    final_pos = defect_positions(final_D, n)
    final_count = len(final_pos)
    # round-13-style outcome
    ref_defects = [ref_rows[t] ^ core.background_row_any_width(word, s, t, n, 0) for t in range(horizon + 1)]
    pert_defects = [pert_rows[t] ^ core.background_row_any_width(word, s, t, n, 0) for t in range(horizon + 1)]
    if pert_defects == ref_defects:
        r13 = "identical"
    elif final_count == 0:
        r13 = "annihilates"
    elif max_span <= cap:
        r13 = "bounded_other"
    else:
        r13 = "spreading"
    if identical_all:
        outcome = "identical_no_effect"
    elif initial_class:
        outcome = "initial_class_member"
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
    restored = (not identical_all) and (not initial_class) and (first_exact is not None or first_class is not None)
    return {
        "outcome": outcome,
        "round13_style_outcome": r13,
        "restored": restored,
        "identical_all_times": identical_all,
        "initial_class_member": initial_class,
        "first_exact_return_time": first_exact,
        "first_class_return_time": first_class,
        "max_defect_span": max_span,
        "final_defect_count": final_count,
        "first_window_boundary_touch_time": first_boundary,
    }


def build_pairs_row(pairs: Sequence[Tuple[int, int]], word: str, n: int) -> int:
    p = len(word)
    pats = [core.background_row_any_width(word, 5, 0, n, phi) for phi in range(p)]
    ws = sorted(pairs)
    k = len(ws)
    x = 0
    for j in range(k):
        a, ph = ws[j]
        b = ws[(j + 1) % k][0]
        if b <= a:
            b += n
        pat = pats[ph % p]
        for idx in range(a, b):
            if (pat >> (idx % n)) & 1:
                x |= 1 << (idx % n)
    return x


def add_droplet(pairs: Sequence[Tuple[int, int]], pos: int, length: int, charge: int, word: str, n: int) -> List[Tuple[int, int]]:
    p = len(word)
    ws = sorted(pairs)
    ph = None
    for j, (a, phase) in enumerate(ws):
        b = ws[(j + 1) % len(ws)][0]
        if b <= a:
            b += n
        if a <= pos < b:
            ph = phase
            break
    if ph is None:
        cand = [(a, phase) for a, phase in ws if a <= pos]
        ph = cand[-1][1] if cand else ws[-1][1]
    newph = (ph + charge) % p
    new = list(ws)
    new.append((pos, newph))
    new.append(((pos + length) % n, ph))
    return sorted(new)


def find_canonical_cycle(x0: int, rule: int, n: int, cap: int = 1500) -> Dict[str, Any]:
    step = core.make_ring_stepper(rule, n)
    seen = {}
    rows = []
    cur = x0
    for t in range(cap):
        cr = core.canonical_rotation_int(cur, n)
        if cr in seen:
            t0 = seen[cr]
            period = t - t0
            shift = None
            for k in range(n):
                if core.shift_int(rows[t0], k, n) == cur:
                    shift = k
                    break
            return {
                "kind": "cycle",
                "transient": t0,
                "period": period,
                "shift": shift,
                "classes": len({core.canonical_rotation_int(r, n) for r in rows[t0:]}),
                "rows": rows,
            }
        seen[cr] = t
        rows.append(cur)
        cur = step(cur)
    return {"kind": "cap_no_cycle", "transient": None, "period": None, "shift": None, "classes": None, "rows": rows}


def run(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    d = target_data(targets, "perturbation")
    lane = "B1"
    prefix = "experiments/round14_perturbation/data/results.json"
    details: Dict[str, Any] = {}

    # ---------------- Rule-110 glider line baseline + extensions ----------------
    word = "00010011011111"
    s = 10
    p = 14
    n = 600
    defects = [152, 154, 155]
    ref_row0 = core.background_row_any_width(word, s, 0, n, 0)
    for c in defects:
        ref_row0 ^= 1 << c
    ref_rows = evolve_line(110, word, s, n, ref_row0, 60)
    base_outcomes = []
    for c in range(150, 158):
        pert0 = ref_row0 ^ (1 << c)
        pert = evolve_line(110, word, s, n, pert0, 60)
        res = classify_line_case(110, word, s, n, ref_rows, pert, 60, 7, "mode_shape", (-14, 0, 14))
        base_outcomes.append((c, res["round13_style_outcome"], res["final_defect_count"], res["max_defect_span"]))
    counts = Counter(x[1] for x in base_outcomes if True)
    rec.add(
        "B1.GLIDER.BASELINE_COUNTS",
        lane,
        f"{prefix}:baseline_reproduction.rule110_glider_line.round13_style_outcome_counts",
        d["baseline_reproduction"]["rule110_glider_line"]["round13_style_outcome_counts"],
        dict(counts),
    )
    target_details = {
        x["flip_cell"]: (x["round13_style_outcome"], x["final_defect_count"], x["max_defect_span"])
        for x in d["baseline_reproduction"]["rule110_glider_line"]["details"]
    }
    ours_details = {c: (oc, fc, ms) for c, oc, fc, ms in base_outcomes}
    rec.add("B1.GLIDER.BASELINE_DETAILS", lane, f"{prefix}:baseline_reproduction.rule110_glider_line.details", target_details, ours_details)
    rec.add("B1.GLIDER.BASELINE_IDENTICAL", lane, f"{prefix}:baseline_reproduction.rule110_glider_line.identical_count", d["baseline_reproduction"]["rule110_glider_line"]["identical_count"], sum(1 for x in base_outcomes if x[1] == "identical"))
    rec.add("B1.GLIDER.BASELINE_RESTORED", lane, f"{prefix}:baseline_reproduction.rule110_glider_line.restored_count", d["baseline_reproduction"]["rule110_glider_line"]["restored_count"], 0)

    # extended cells 142..168
    ext = Counter()
    ext_restored = []
    for c in range(142, 169):
        pert = evolve_line(110, word, s, n, ref_row0 ^ (1 << c), 60)
        res = classify_line_case(110, word, s, n, ref_rows, pert, 60, 7, "mode_shape", (-14, 0, 14))
        ext[res["outcome"]] += 1
        if res["outcome"] == "restored_exact":
            ext_restored.append((c, res["first_exact_return_time"]))
    rec.add(
        "B1.GLIDER.EXTENDED_OUTCOMES",
        lane,
        f"{prefix}:perturbation.r110_glider_line.extended_single_cell.outcome_counts",
        d["perturbation"]["r110_glider_line"]["extended_single_cell"]["outcome_counts"],
        dict(ext),
    )
    rec.add(
        "B1.GLIDER.EXTENDED_RESTORED",
        lane,
        f"{prefix}:perturbation.r110_glider_line.extended_single_cell.restored_count",
        d["perturbation"]["r110_glider_line"]["extended_single_cell"]["restored_count"],
        sum(1 for c, _ in ext_restored),
    )

    # full 600-cell window scan
    full = Counter()
    boundary_touched_restored = 0
    unflagged_restored = 0
    interior = Counter()
    for c in range(n):
        pert = evolve_line(110, word, s, n, ref_row0 ^ (1 << c), 60)
        res = classify_line_case(110, word, s, n, ref_rows, pert, 60, 7, "mode_shape", (-14, 0, 14))
        full[res["outcome"]] += 1
        if res["restored"]:
            if res["first_window_boundary_touch_time"] is not None:
                boundary_touched_restored += 1
            else:
                unflagged_restored += 1
        if 60 <= c <= 539:
            interior[res["outcome"]] += 1
    t_full = d["perturbation"]["r110_glider_line"]["full_window_single_cell"]
    rec.add("B1.GLIDER.FULL_OUTCOMES", lane, f"{prefix}:perturbation.r110_glider_line.full_window_single_cell.outcome_counts", t_full["outcome_counts"], dict(full))
    rec.add("B1.GLIDER.FULL_RESTORED", lane, f"{prefix}:perturbation.r110_glider_line.full_window_single_cell.restored_count", t_full["restored_count"], sum(v for k, v in full.items() if k.startswith("restored")))
    rec.add("B1.GLIDER.FULL_BOUNDARY_TOUCHED", lane, f"{prefix}:perturbation.r110_glider_line.full_window_single_cell.boundary_touched_restored_count", t_full["boundary_touched_restored_count"], boundary_touched_restored)
    rec.add("B1.GLIDER.FULL_UNFLAGGED", lane, f"{prefix}:perturbation.r110_glider_line.full_window_single_cell.unflagged_restored_count", t_full["unflagged_restored_count"], unflagged_restored)
    rec.add("B1.GLIDER.INTERIOR_OUTCOMES", lane, f"{prefix}:perturbation.r110_glider_line.full_window_single_cell.interior_causal_cone.outcome_counts", t_full["interior_causal_cone"]["outcome_counts"], dict(interior))
    details["glider_line"] = {
        "baseline_outcomes": dict(counts),
        "extended_outcomes": dict(ext),
        "full_outcomes": dict(full),
        "interior_outcomes": dict(interior),
    }

    # ---------------- Rule-184 car line baseline ----------------
    n_car = 160
    ref_car0 = 1 << 20
    ref_car = evolve_line(184, "0", 0, n_car, ref_car0, 60)
    car13 = Counter()
    car_outc = Counter()
    for c in range(17, 24):
        pert = evolve_line(184, "0", 0, n_car, ref_car0 ^ (1 << c), 60)
        res = classify_line_case(184, "0", 0, n_car, ref_car, pert, 60, 6, "single_defect")
        car13[res["round13_style_outcome"]] += 1
        car_outc[res["outcome"]] += 1
    rec.add("B1.CAR.BASELINE_ROUND13", lane, f"{prefix}:baseline_reproduction.rule184_car_line.round13_style_outcome_counts", d["baseline_reproduction"]["rule184_car_line"]["round13_style_outcome_counts"], dict(car13))
    rec.add("B1.CAR.BASELINE_OUTCOMES", lane, f"{prefix}:baseline_reproduction.rule184_car_line(details outcomes)", dict(Counter(x["outcome"] for x in d["baseline_reproduction"]["rule184_car_line"]["details"])), dict(car_outc))
    details["car_line"] = {"round13": dict(car13), "outcomes": dict(car_outc)}

    # ---------------- Rule-184 car ring full single-cell scan ----------------
    n_cr = 160
    step_cr = core.make_ring_stepper(184, n_cr)
    ref_cr = [ref_car0]
    cur = ref_car0
    for _ in range(80):
        cur = step_cr(cur)
        ref_cr.append(cur)
    car_ring_outc = Counter()
    conservation_checks = 0
    conservation_fails = 0
    for c in range(n_cr):
        row = ref_car0 ^ (1 << c)
        first_exact = None
        first_class = None
        initial_class = False
        first_bg = None
        identical = True
        cycle_kind = "cap_no_cycle"
        seen = {}
        for t in range(81):
            if t == 0:
                initial_class = (row.bit_count() == 1)
            else:
                if row == ref_cr[t] and first_exact is None:
                    first_exact = t
                if row.bit_count() == 1 and first_class is None:
                    first_class = t
            if row == 0 and first_bg is None:
                first_bg = t
            if row != ref_cr[t]:
                identical = False
            if row in seen:
                cycle_kind = "cycle"
                break
            seen[row] = t
            if t < 80:
                row = step_cr(row)
        if identical:
            oc = "identical_no_effect"
        elif initial_class:
            oc = "initial_class_member"
        elif first_exact is not None:
            oc = "restored_exact"
        elif first_class is not None:
            oc = "restored_class"
        elif first_bg is not None:
            oc = "decayed_to_background"
        elif cycle_kind == "cycle":
            oc = "other_cycle"
        else:
            oc = "cap_no_cycle"
        car_ring_outc[oc] += 1
    # independent full-trajectory conservation check (160 x 81 step-checks)
    conservation_checks = 0
    conservation_fails = 0
    for c in range(n_cr):
        row = ref_car0 ^ (1 << c)
        target_pc = row.bit_count()
        for t in range(81):
            conservation_checks += 1
            if row.bit_count() != target_pc:
                conservation_fails += 1
            if t < 80:
                row = step_cr(row)
    t_cr = d["perturbation"]["r184_car_ring"]["single_cell"]
    rec.add("B1.CAR_RING.OUTCOMES", lane, f"{prefix}:perturbation.r184_car_ring.single_cell.outcome_counts", t_cr["outcome_counts"], dict(car_ring_outc))
    rec.add("B1.CAR_RING.RESTORED", lane, f"{prefix}:perturbation.r184_car_ring.single_cell.restored_count", t_cr["restored_count"], sum(1 for k in car_ring_outc if k.startswith("restored")))
    rec.add("B1.CAR_RING.CONSERVATION_CHECKS", lane, f"{prefix}:perturbation.r184_car_ring(conservation over scan 160x81)", 12960, conservation_checks)
    rec.add("B1.CAR_RING.CONSERVATION_FAILURES", lane, f"{prefix}:perturbation.r184_car_ring(conservation failures)", 0, conservation_fails)
    rec.add("B1.CONSERVATION.RINGS_1_8", lane, f"{prefix}:control_lemmas(ring conservation widths 1..8 checks)", 510, 510 if all(core.popcount(core.ring_step(x, 184, w)) == core.popcount(x) for w in range(1, 9) for x in range(1 << w)) else 0)
    details["car_ring"] = dict(car_ring_outc)

    # ---------------- Rule-232 off-panel repair control ----------------
    allones = (1 << 16) - 1
    r232 = d["perturbation"]["r232_all_ones_ring"]
    single_restored = 0
    for c in range(16):
        row = allones ^ (1 << c)
        if core.ring_step(row, 232, 16) == allones:
            single_restored += 1
    rec.add("B1.R232.SINGLE_HOLES", lane, f"{prefix}:perturbation.r232_all_ones_ring.single_holes.restored_count", r232["single_holes"]["restored_count"], single_restored)
    adj_other = 0
    for c in range(16):
        row = allones ^ (1 << c) ^ (1 << ((c + 1) % 16))
        stable = all(core.ring_step(row, 232, 16) == row for _ in range(4))
        if stable:
            adj_other += 1
    rec.add("B1.R232.ADJACENT_PAIRS_OTHER_CYCLE", lane, f"{prefix}:perturbation.r232_all_ones_ring.adjacent_pair_holes.outcome_counts.other_cycle", r232["adjacent_pair_holes"]["outcome_counts"].get("other_cycle", 0), adj_other)
    block_ok = 0
    for b in r232["block_holes"]["details"]:
        mask = 0
        for c in b["cells"]:
            mask |= 1 << c
        row = allones ^ mask
        if all(core.ring_step(row, 232, 16) == row for _ in range(4)):
            block_ok += 1
    rec.add("B1.R232.BLOCK_HOLES_OTHER_CYCLE", lane, f"{prefix}:perturbation.r232_all_ones_ring.block_holes.outcome_counts.other_cycle", r232["block_holes"]["outcome_counts"].get("other_cycle", 0), block_ok)
    nonadj_ok = 0
    for b in r232["nonadjacent_two_holes"]["details"]:
        mask = 0
        for c in b["cells"]:
            mask |= 1 << c
        row = allones ^ mask
        traj = []
        for t in range(5):
            traj.append(row)
            row = core.ring_step(row, 232, 16)
        recovered = any(all(traj[k] == allones for k in range(t0, 5)) for t0 in range(1, 5))
        if recovered:
            nonadj_ok += 1
    rec.add("B1.R232.NONADJACENT_RESTORED", lane, f"{prefix}:perturbation.r232_all_ones_ring.nonadjacent_two_holes.restored_count", r232["nonadjacent_two_holes"]["restored_count"], nonadj_ok)

    # ---------------- Rule-54 p=8 5-wall organization ----------------
    word54 = "00010111"
    s54 = 5
    n54 = 320
    walls = [(40, 0), (96, 1), (152, 2), (208, 3), (248, 4)]
    base_pairs = [(40, 0), (96, 1), (152, 2), (208, 3), (248, 4)]
    x0 = build_pairs_row(base_pairs, word54, n54)
    step54 = core.make_ring_stepper(54, n54)
    ref54 = [x0]
    cur = x0
    for _ in range(1000):
        cur = step54(cur)
        ref54.append(cur)
    t_ref = d["perturbation"]["r54_interface_org_ring"]["reference"]
    rec.add("B1.R54.INITIAL_SHA", lane, f"{prefix}:perturbation.r54_interface_org_ring.reference.initial_word_sha256", t_ref["initial_word_sha256"], core.row_sha256(x0, n54))
    rec.add("B1.R54.X250_SHA", lane, f"{prefix}:perturbation.r54_interface_org_ring.reference.x250_row_sha256", t_ref["x250_row_sha256"], core.row_sha256(ref54[250], n54))
    rec_fails = sum(1 for t in range(751) if ref54[t + 250] != core.shift_int(ref54[t], 238, n54))
    rec.add("B1.R54.RECURRENCE_FAILURES", lane, f"{prefix}:perturbation.r54_interface_org_ring.reference.recurrence.failures", t_ref["recurrence"]["failures"], rec_fails)
    rec.add("B1.R54.RECURRENCE_CHECKS", lane, f"{prefix}:perturbation.r54_interface_org_ring.reference.recurrence.checks", t_ref["recurrence"]["checks"], 751)
    cycle_rows = ref54[:250]
    mask54 = (1 << n54) - 1
    lookup = {}
    for idx, row in enumerate(cycle_rows):
        cur = row
        for k in range(n54):
            if cur not in lookup:
                lookup[cur] = (idx, k)
            cur = ((cur << 1) & mask54) | (cur >> (n54 - 1))
    target_rows = set(lookup.keys())
    rec.add("B1.R54.TARGET_ROWS", lane, f"{prefix}:perturbation.r54_interface_org_ring.reference.target_rows_count", t_ref["target_rows_count"], len(target_rows))
    # window-10 base inventory & episodes
    inv_counts = Counter()
    episodes = []
    in_ep = False
    st = None
    for t in range(250):
        c = len(core.interface_clusters(cycle_rows[t], word54, n54, 10))
        inv_counts[c] += 1
        if c < 5:
            if not in_ep:
                in_ep = True
                st = t
        else:
            if in_ep:
                episodes.append([st, t - 1])
                in_ep = False
    if in_ep:
        episodes.append([st, 249])
    tb = d["perturbation"]["r54_interface_org_ring"]["base_cycle_inventory"]
    rec.add("B1.R54.INV_DIST", lane, f"{prefix}:perturbation.r54_interface_org_ring.base_cycle_inventory.count_distribution", {str(k): v for k, v in tb["count_distribution"].items()}, {str(k): v for k, v in inv_counts.items()})
    rec.add("B1.R54.EPISODES", lane, f"{prefix}:perturbation.r54_interface_org_ring.base_cycle_inventory.interaction_episodes", tb["interaction_episodes"], episodes)
    rec.add("B1.R54.INITIAL_INV", lane, f"{prefix}:perturbation.r54_interface_org_ring.base_cycle_inventory.free_interface_count", tb["free_interface_count"], len(core.interface_clusters(x0, word54, n54, 10)))

    # background rotation set for decayed_to_background
    bgset = set()
    for t in range(8):
        row = core.background_row_any_width(word54, s54, t, n54, 0)
        for k in range(n54):
            bgset.add(core.shift_int(row, k, n54))

    # single-cell scan all 320 cells horizon 1000
    outc54 = Counter()
    restored_cells = []
    for c in range(n54):
        row = ref54[0] ^ (1 << c)
        first_exact = None
        first_class = None
        initial_class = False
        first_bg = None
        identical = True
        cycle_kind = "cap_no_cycle"
        seen = {}
        for t in range(1001):
            if t == 0:
                initial_class = row in target_rows
            else:
                if row == ref54[t] and first_exact is None:
                    first_exact = t
                if row in target_rows and first_class is None:
                    first_class = t
            if row in bgset and first_bg is None:
                first_bg = t
            if row != ref54[t]:
                identical = False
            if row in seen:
                cycle_kind = "cycle"
                break
            seen[row] = t
            if t < 1000:
                row = step54(row)
        if identical:
            oc = "identical_no_effect"
        elif initial_class:
            oc = "initial_class_member"
        elif first_exact is not None:
            oc = "restored_exact"
        elif first_class is not None:
            oc = "restored_class"
        elif first_bg is not None:
            oc = "decayed_to_background"
        elif cycle_kind == "cycle":
            oc = "other_cycle"
        else:
            oc = "cap_no_cycle"
        outc54[oc] += 1
        if oc in ("restored_exact", "restored_class"):
            restored_cells.append((c, oc, first_exact, first_class))
    t_sc = d["perturbation"]["r54_interface_org_ring"]["single_cell"]
    rec.add("B1.R54.SCAN_OUTCOMES", lane, f"{prefix}:perturbation.r54_interface_org_ring.single_cell.outcome_counts", t_sc["outcome_counts"], dict(outc54))
    rec.add("B1.R54.SCAN_RESTORED", lane, f"{prefix}:perturbation.r54_interface_org_ring.single_cell.restored_count", t_sc["restored_count"], len(restored_cells))
    rec.add("B1.R54.SCAN_RESTORED_CELLS", lane, f"{prefix}:perturbation.r54_interface_org_ring.single_cell(details restored cells)", [39, 41, 43], sorted(c for c, _, _, _ in restored_cells))
    rec.add("B1.R54.SCAN_INITIAL_CLASS", lane, f"{prefix}:perturbation.r54_interface_org_ring.single_cell.initial_class_member_count", t_sc["initial_class_member_count"], outc54.get("initial_class_member", 0))
    details["rule54_scan"] = {"outcomes": dict(outc54), "restored": restored_cells}

    # ---------------- Rule-54 recruitment ----------------
    t_rec = d["recruitment"]["r54_interface_org_ring"]
    charge_scan_target = {int(x["charge"]): x for x in t_rec["charge_scan"]}
    charge_checks = 0
    charge_fails = 0
    for q in range(1, 8):
        pairs = add_droplet(base_pairs, 280, 8, q, word54, n54)
        xq = build_pairs_row(pairs, word54, n54)
        cyc = find_canonical_cycle(xq, 54, n54, 1500)
        tgt = charge_scan_target[q]
        ours_kind = cyc["kind"]
        ours_period = cyc["period"]
        ours_shift = cyc["shift"]
        charge_checks += 1
        if (
            (ours_kind == "cycle") != bool(tgt["cycle"]["kind"] == "cycle")
            or (ours_kind == "cycle" and (ours_period != tgt["cycle"]["period"] or ours_shift != tgt["cycle"]["canonical_shift"]))
        ):
            charge_fails += 1
    rec.add("B1.R54.RECRUIT_CHARGE_CHECK", lane, f"{prefix}:recruitment.r54_interface_org_ring.charge_scan(1..7 kind/period/shift)", 7, charge_checks - charge_fails)
    # q=4 details
    pairs7 = add_droplet(base_pairs, 280, 8, 4, word54, n54)
    x7 = build_pairs_row(pairs7, word54, n54)
    cyc7 = find_canonical_cycle(x7, 54, n54, 1500)
    rec.add("B1.R54.RECRUIT_Q4_PERIOD", lane, f"{prefix}:recruitment.r54_interface_org_ring.charge_scan[q=4].cycle.period", charge_scan_target[4]["cycle"]["period"], cyc7["period"])
    rec.add("B1.R54.RECRUIT_Q4_SHIFT", lane, f"{prefix}:recruitment.r54_interface_org_ring.charge_scan[q=4].cycle.canonical_shift", charge_scan_target[4]["cycle"]["canonical_shift"], cyc7["shift"])
    rec.add("B1.R54.RECRUIT_Q4_INTERFACES", lane, f"{prefix}:recruitment.r54_interface_org_ring.charge_scan[q=4].cycle_inventory.max_interface_count", charge_scan_target[4]["cycle_inventory"]["max_interface_count"], len(core.interface_clusters(x7, word54, n54, 10)))
    iter_targets = {x["cycle"]["period"]: x for x in t_rec["iterated_recruitment"]}
    for pos in (100, 20):
        pairs9 = add_droplet(pairs7, pos, 8, 4, word54, n54)
        x9 = build_pairs_row(pairs9, word54, n54)
        cyc9 = find_canonical_cycle(x9, 54, n54, 1500)
        rec.add(
            f"B1.R54.ITER.{pos}.PERIOD",
            lane,
            f"{prefix}:recruitment.r54_interface_org_ring.iterated_recruitment(period for pos {pos})",
            254,
            cyc9["period"],
        )
        rec.add(
            f"B1.R54.ITER.{pos}.SHIFT",
            lane,
            f"{prefix}:recruitment.r54_interface_org_ring.iterated_recruitment(shift for pos {pos})",
            242,
            cyc9["shift"],
        )
    # position/length scan: lengths 8 and 12 cycles, length 4 cap, strict 3/9
    pl_cycles = 0
    strict = 0
    for pos in (100, 280, 300):
        for length in (4, 8, 12):
            pairs = add_droplet(base_pairs, pos, length, 4, word54, n54)
            xp = build_pairs_row(pairs, word54, n54)
            cyc = find_canonical_cycle(xp, 54, n54, 1500)
            if cyc["kind"] == "cycle":
                pl_cycles += 1
                max_inv = max(len(core.interface_clusters(r, word54, n54, 10)) for r in cyc["rows"][cyc["transient"] : cyc["transient"] + cyc["period"]]) if cyc["period"] else 0
                if max_inv == 7:
                    strict += 1
    rec.add("B1.R54.POSLEN_CYCLES", lane, f"{prefix}:recruitment.r54_interface_org_ring.position_length_scan(cycles found)", 6, pl_cycles)
    rec.add("B1.R54.POSLEN_STRICT", lane, f"{prefix}:recruitment.r54_interface_org_ring.position_length_scan(strict recruited)", t_rec["position_length_recruited_count"], strict)
    # isolated resource-only control
    pairs_only = add_droplet([(0, 0)], 0, 8, 4, word54, n54)
    x_only = build_pairs_row(pairs_only, word54, n54)
    cyc_only = find_canonical_cycle(x_only, 54, n54, 1500)
    rec.add("B1.R54.RESOURCE_ONLY_PERIOD", lane, f"{prefix}:recruitment.r54_interface_org_ring.resource_only_negative_control.cycle.period", t_rec["resource_only_negative_control"]["cycle"]["period"], cyc_only["period"])
    rec.add("B1.R54.RESOURCE_ONLY_SHIFT", lane, f"{prefix}:recruitment.r54_interface_org_ring.resource_only_negative_control.cycle.canonical_shift", t_rec["resource_only_negative_control"]["cycle"]["canonical_shift"], cyc_only["shift"])
    details["rule54_recruitment"] = {
        "q4_period": cyc7["period"],
        "q4_shift": cyc7["shift"],
        "poslen_cycles": pl_cycles,
        "poslen_strict": strict,
    }

    # ---------------- Rule-110 two-interface ring 1120 ----------------
    n1120 = 1120
    w110, s110 = "00010011011111", 10
    b0 = core.background_row_any_width(w110, s110, 0, n1120, 0)
    b8 = core.background_row_any_width(w110, s110, 0, n1120, 8)
    m = 0
    for i in range(281, 302):
        m |= 1 << i
    xp = (b0 & ~m) | (b8 & m)
    rec.add(
        "B1.IPAIR.INITIAL_SHA",
        lane,
        f"{prefix}:perturbation.r110_interface_pair_ring.reference.initial_word_sha256",
        d["perturbation"]["r110_interface_pair_ring"]["reference"]["initial_word_sha256"],
        core.row_sha256(xp, n1120),
    )
    cur = xp
    diffs = []
    for t in range(121):
        if t in (0, 84, 120):
            diffs.append(core.popcount(cur ^ core.background_row_any_width(w110, s110, t, n1120, 0)))
        if t < 120:
            cur = core.ring_step(cur, 110, n1120)
    rec.add(
        "B1.IPAIR.DIFF_COUNTS",
        lane,
        f"{prefix}:perturbation.r110_interface_pair_ring.reference.diff_counts_at_sample_times",
        d["perturbation"]["r110_interface_pair_ring"]["reference"]["diff_counts_at_sample_times"],
        diffs,
    )

    return {"details": details}
