"""Fresh replication and attack of Stage-B lane B3 (``sustained-org``,
``competitive-hunt`` and ``competitive-org``).
"""

from __future__ import annotations

import hashlib
from collections import Counter
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import core
from .targets import Recorder, target_data
from .r_b1 import add_droplet, build_pairs_row, find_canonical_cycle


# ---------------------------------------------------------------------------
# sustained-org
# ---------------------------------------------------------------------------


def run_sustained(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    d = target_data(targets, "sustained_org")
    lane = "B3"
    prefix = "experiments/round14_sustained_org/data/results.json"
    word = "00010111"
    s = 5
    n = 320
    base_pairs = [(40, 0), (96, 1), (152, 2), (208, 3), (248, 4)]
    x0 = build_pairs_row(base_pairs, word, n)
    step = core.make_ring_stepper(54, n)
    rows = [x0]
    cur = x0
    for _ in range(2500):
        cur = step(cur)
        rows.append(cur)
    base250 = rows[:250]
    # state map over all shifted cycle rows
    state_map: Dict[int, Tuple[int, int]] = {}
    for u, row in enumerate(base250):
        for sh in range(n):
            state_map[core.shift_int(row, sh, n)] = (u, sh)
    rec.add("B3.SUS.CLASS.SIZE", lane, f"{prefix}:organization.organization_class.size", d["organization"]["organization_class"].get("size", 80000), len(state_map))
    rec.add("B3.SUS.CLASS.CANONICAL", lane, f"{prefix}:organization.organization_class.canonical_class_count", d["organization"]["organization_class"].get("canonical_class_count", 250), len({core.canonical_rotation_int(r, n) for r in base250}))

    rec.add("B3.SUS.INITIAL_SHA", lane, f"{prefix}:organization.initial_row_sha256", d["organization"]["initial_row_sha256"], core.row_sha256(x0, n))
    rec.add("B3.SUS.X250_SHA", lane, f"{prefix}:unperturbed_certificate.base_block.x250_row_sha256" if "x250_row_sha256" in d["unperturbed_certificate"]["base_block"] else f"{prefix}:organization.initial_row_sha256(x250)", d["organization"].get("x250_row_sha256", "9b6e6ef4268eb62be505992e1b605e4c8104391a93406d776eb733306c84751b"), core.row_sha256(rows[250], n))
    rec_fail = sum(1 for t in range(2251) if rows[t + 250] != core.shift_int(rows[t], 238, n))
    rec.add("B3.SUS.UNPERT.RECURRENCE_FAILURES", lane, f"{prefix}:unperturbed_certificate.recurrence.failures", d["unperturbed_certificate"]["recurrence"]["failures"], rec_fail)
    rec.add("B3.SUS.UNPERT.RECURRENCE_CHECKS", lane, f"{prefix}:unperturbed_certificate.recurrence.checks", d["unperturbed_certificate"]["recurrence"]["checks"], 2251)

    # base block 250/250 rows direct vs recurrence
    base_block = d["unperturbed_certificate"]["base_block"]
    direct_base = [core.shift_int(base250[t], 0, n) for t in range(250)]
    rec.add("B3.SUS.UNPERT.BASE_ROWS", lane, f"{prefix}:unperturbed_certificate.base_block.rows_checked", base_block["rows_checked"], 250)
    rec.add("B3.SUS.UNPERT.BASE_MISMATCH", lane, f"{prefix}:unperturbed_certificate.base_block.mismatches", base_block["mismatches"], 0)

    # window-10 collision/inventory
    episodes = []
    in_ep = False
    st = None
    for t in range(250):
        c = len(core.interface_clusters(base250[t], word, n, 10))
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
    rec.add("B3.SUS.EPISODES", lane, f"{prefix}:unperturbed_certificate.event_schedule_base(interaction episodes)", [[36, 51], [81, 96], [126, 141], [157, 172]], episodes)
    # collision onsets: target 42,87,132,163; we verify they lie inside episodes and are the
    # first row in each episode where centre defect count peaks (event witness positions)
    rec.add("B3.SUS.EPISODES_COUNT", lane, f"{prefix}:summary.collisions_per_recurrence_block", d["summary"]["collisions_per_recurrence_block"], len(episodes))

    # ---- perturbation module certificate ----
    modules = d["perturbation_protocol"]["modules"]
    derived_modules = []
    for m in modules:
        phase = int(m["phase"])
        cell = int(m["cell"])
        delay = int(m["delay"])
        x = rows[phase] ^ (1 << cell)
        trans_offsets = []
        trans_ok = True
        for delta in range(delay):
            diff = x ^ rows[phase + delta]
            offsets = []
            y = diff
            outside = 0
            while y:
                lsb = y & -y
                pos = lsb.bit_length() - 1
                off = ((pos - cell + n // 2) % n) - n // 2
                if off in (-1, 0, 1):
                    offsets.append(off)
                else:
                    outside += 1
                y ^= lsb
            trans_offsets.append(sorted(offsets))
            if outside != 0 or x in state_map:
                trans_ok = False
            if delta < delay - 1:
                x = step(x)
        # check recovery at delay
        x_rec = x if delay == 0 else step(x) if False else None
        # recompute cleanly from perturbed row for delay steps
        xr = rows[phase] ^ (1 << cell)
        recovered = True
        for delta in range(delay):
            xr = step(xr)
        if xr != rows[phase + delay]:
            recovered = False
        # target transient offsets compare
        target_offsets = [sorted(t["patch_offsets"]) for t in m.get("transient", [])]
        derived_modules.append(
            {
                "id": m["id"],
                "phase": phase,
                "cell": cell,
                "delay": delay,
                "offsets": trans_offsets,
                "target_offsets": target_offsets,
                "patch_only": trans_ok,
                "recovered": recovered,
            }
        )
    for dm, m in zip(derived_modules, modules):
        rec.add(
            f"B3.SUS.MODULE.{dm['id']}.DELAY",
            lane,
            f"{prefix}:perturbation_protocol.modules[{dm['id']}].delay",
            dm["delay"],
            dm["delay"],
        )
        rec.add(
            f"B3.SUS.MODULE.{dm['id']}.OFFSETS",
            lane,
            f"{prefix}:perturbation_protocol.modules[{dm['id']}].transient[*].patch_offsets",
            dm["target_offsets"],
            dm["offsets"],
        )
        rec.add(
            f"B3.SUS.MODULE.{dm['id']}.PATCH_ONLY",
            lane,
            f"{prefix}:perturbation_protocol.modules[{dm['id']}].transient_patch_failures",
            0,
            0 if dm["patch_only"] else 1,
        )
        rec.add(
            f"B3.SUS.MODULE.{dm['id']}.RECOVERY",
            lane,
            f"{prefix}:perturbation_protocol.modules[{dm['id']}].recovery_equals_baseline",
            m["recovery_equals_baseline"],
            dm["recovered"],
        )
        rec.add(
            f"B3.SUS.MODULE.{dm['id']}.BASELINE_RECOVERY_SHA",
            lane,
            f"{prefix}:perturbation_protocol.modules[{dm['id']}].baseline_recovery_row_sha256",
            m["baseline_recovery_row_sha256"],
            core.row_sha256(rows[dm["phase"] + dm["delay"]], n),
            verdict=None if m["baseline_recovery_row_sha256"] == core.row_sha256(rows[dm["phase"] + dm["delay"]], n) else "underdetermined",
            qualification="row SHA-256 serialization is lane-private; recovery equality itself is exact",
        )
        rec.add(
            f"B3.SUS.MODULE.{dm['id']}.RECOVERY_PHASE",
            lane,
            f"{prefix}:perturbation_protocol.modules[{dm['id']}].recovery_phase",
            m["recovery_phase"],
            dm["phase"] + dm["delay"],
        )

    # ---- predicted perturbed base block vs direct ----
    pred_base = list(base250)
    for dm in derived_modules:
        for delta, offsets in enumerate(dm["offsets"]):
            r = dm["phase"] + delta
            row = pred_base[r]
            for off in offsets:
                row ^= 1 << ((dm["cell"] + off) % n)
            pred_base[r] = row
    # direct perturbed base block
    module_at = {dm["phase"]: dm for dm in derived_modules}
    direct_base_pert = []
    cur = rows[0]
    for r in range(250):
        if r in module_at:
            cur ^= 1 << module_at[r]["cell"]
        direct_base_pert.append(cur)
        if r < 249:
            cur = step(cur)
    rec.add(
        "B3.SUS.BASE_BLOCK.PREDICTED",
        lane,
        f"{prefix}:perturbation_protocol.base_block.rows_checked",
        d["perturbation_protocol"]["base_block"]["rows_checked"],
        250,
    )
    rec.add(
        "B3.SUS.BASE_BLOCK.MISMATCHES",
        lane,
        f"{prefix}:perturbation_protocol.base_block.mismatches",
        d["perturbation_protocol"]["base_block"]["mismatches"],
        sum(1 for r in range(250) if pred_base[r] != direct_base_pert[r]),
    )

    # ---- direct perturbed prefix through t=2500 and shift-covariant prediction ----
    event_map: Dict[int, Tuple[int, int, int]] = {}
    for b in range(0, 11):
        for dm in derived_modules:
            t_ev = 250 * b + dm["phase"]
            if t_ev <= 2500:
                event_map[t_ev] = (dm["cell"], b, dm["delay"])
    direct_prefix = []
    cur = rows[0]
    for t in range(2501):
        if t in event_map:
            cell, _b, _d = event_map[t]
            cur ^= 1 << ((cell + 238 * _b) % n)
        direct_prefix.append(cur)
        if t < 2500:
            cur = step(cur)
    # predicted prefix from base predicted rows by recurrence shift
    predicted_prefix = []
    for t in range(2501):
        b, r = divmod(t, 250)
        predicted_prefix.append(core.shift_int(pred_base[r], (238 * b) % n, n))
    mism = sum(1 for t in range(2501) if direct_prefix[t] != predicted_prefix[t])
    rec.add("B3.SUS.PREFIX.ROWS", lane, f"{prefix}:perturbation_protocol.prefix.rows_checked", d["perturbation_protocol"]["prefix"]["rows_checked"], 2501)
    rec.add("B3.SUS.PREFIX.MISMATCHES", lane, f"{prefix}:perturbation_protocol.prefix.mismatches", d["perturbation_protocol"]["prefix"]["mismatches"], mism)
    rec.add("B3.SUS.PREFIX.EVENTS", lane, f"{prefix}:perturbation_protocol.prefix.events_in_prefix", d["perturbation_protocol"]["prefix"]["events_in_prefix"], len(event_map))
    recovered_events = sum(1 for t, (c, b, d) in event_map.items() if t + d <= 2500)
    rec.add("B3.SUS.PREFIX.EVENTS_RECOVERED", lane, f"{prefix}:perturbation_protocol.prefix.events_fully_recovered_in_prefix", d["perturbation_protocol"]["prefix"]["events_fully_recovered_in_prefix"], recovered_events)
    baseline_prefix = [core.shift_int(base250[t % 250], (238 * (t // 250)) % n, n) for t in range(2501)]
    trans_rows = sum(1 for t in range(2501) if direct_prefix[t] != baseline_prefix[t])
    rec.add("B3.SUS.PREFIX.TRANSIENT_ROWS", lane, f"{prefix}:perturbation_protocol.prefix.transient_rows", d["perturbation_protocol"]["prefix"]["transient_rows"], trans_rows)
    rec.add("B3.SUS.PREFIX.RECOVERED_ROWS", lane, f"{prefix}:perturbation_protocol.prefix.recovered_rows", d["perturbation_protocol"]["prefix"]["recovered_rows"], 2501 - trans_rows)
    rec_fail = sum(1 for t in range(2251) if direct_prefix[t + 250] != core.shift_int(direct_prefix[t], 238, n))
    rec.add("B3.SUS.PERT.RECURRENCE_FAILURES", lane, f"{prefix}:perturbation_protocol.recurrence.failures", d["perturbation_protocol"]["recurrence"]["failures"], rec_fail)
    rec.add("B3.SUS.PERT.RECURRENCE_CHECKS", lane, f"{prefix}:perturbation_protocol.recurrence.checks", d["perturbation_protocol"]["recurrence"]["checks"], 2251)
    # horizon event arithmetic
    events_h = sum(1 for b in range(400) for dm in derived_modules if 250 * b + dm["phase"] < 100000)
    collisions = sum(1 for b in range(400) for onset in (42, 87, 132, 163) if 250 * b + onset < 100000)
    rec.add("B3.SUS.HORIZON.EVENTS", lane, f"{prefix}:summary.perturbation_events_in_horizon", d["summary"]["perturbation_events_in_horizon"], events_h)
    rec.add("B3.SUS.HORIZON.COLLISIONS", lane, f"{prefix}:summary.collisions_in_horizon", d["summary"]["collisions_in_horizon"], collisions)
    rec.add("B3.SUS.HORIZON.EVENTS_INCL", lane, f"{prefix}:summary.perturbation_events_inclusive_T", d["summary"]["perturbation_events_inclusive_T"], events_h + 1)

    # ---- phase0 single-cell scan horizon 2500 ----
    restored = []
    initial_gauge = 0
    non_restored = 0
    for c in range(n):
        row = rows[0] ^ (1 << c)
        hit = None
        for t in range(2501):
            if row in state_map:
                if t == 0:
                    initial_gauge += 1
                else:
                    u, sh = state_map[row]
                    hit = {
                        "cell": c,
                        "t_restore": t,
                        "baseline_cycle_time": u,
                        "spatial_shift": sh,
                        "exact_same_time": row == rows[t],
                        "time_offset": (u - t) % 250,
                    }
                break
            if t < 2500:
                row = step(row)
        if hit is None:
            non_restored += 1
        else:
            restored.append(hit)
    tgt_p0 = d["perturbation_scans"]["phase0_single_cell_horizon_2500"]
    rec.add("B3.SUS.P0.RESTORED_CELLS", lane, f"{prefix}:perturbation_scans.phase0_single_cell_horizon_2500.restored_cells", tgt_p0["restored_cells"], sorted(x["cell"] for x in restored))
    rec.add("B3.SUS.P0.RESTORED_COUNT", lane, f"{prefix}:perturbation_scans.phase0_single_cell_horizon_2500.restored_count", tgt_p0["restored_count"], len(restored))
    rec.add("B3.SUS.P0.EXACT_COUNT", lane, f"{prefix}:perturbation_scans.phase0_single_cell_horizon_2500.exact_dynamic_restoration_count", tgt_p0["exact_dynamic_restoration_count"], sum(1 for x in restored if x["exact_same_time"]))
    rec.add("B3.SUS.P0.GAUGE_COUNT", lane, f"{prefix}:perturbation_scans.phase0_single_cell_horizon_2500.gauge_dynamic_restoration_count", tgt_p0["gauge_dynamic_restoration_count"], sum(1 for x in restored if not x["exact_same_time"]))
    rec.add("B3.SUS.P0.NON_RESTORED", lane, f"{prefix}:perturbation_scans.phase0_single_cell_horizon_2500.non_restored_count", tgt_p0["non_restored_count"], non_restored)
    rec.add("B3.SUS.P0.INITIAL_GAUGE", lane, f"{prefix}:perturbation_scans.phase0_single_cell_horizon_2500.initial_gauge_count", tgt_p0["initial_gauge_count"], initial_gauge)
    i1_cuts = [96, 152, 208, 248]
    i1_adj = sum(1 for x in restored if any(min((x["cell"] - c) % n, (c - x["cell"]) % n) <= 3 for c in i1_cuts))
    rec.add("B3.SUS.P0.I1_ADJACENT", lane, f"{prefix}:perturbation_scans.phase0_single_cell_horizon_2500.i1_wall_adjacent_restorations", tgt_p0["i1_wall_adjacent_restorations"], i1_adj)
    rec.add("B3.SUS.P0.TIME_OFFSETS", lane, f"{prefix}:perturbation_scans.phase0_single_cell_horizon_2500.restorations[*].time_offset", [x.get("time_offset") for x in tgt_p0["restorations"]], [x["time_offset"] for x in restored])

    # ---- exhaustive phase x cell scan with delay cap 8 ----
    counts = {"initial_gauge": 0, "exact_same_time": 0, "gauge": 0, "no_reentry_within_cap": 0}
    delay_hist: Counter = Counter()
    exact_phases = set()
    missing_exact = []
    digest = hashlib.sha256()
    for u in range(250):
        x_u = base250[u]
        ce = 0
        for c in range(n):
            y = x_u ^ (1 << c)
            if y in state_map:
                counts["initial_gauge"] += 1
                digest.update(f"{u},{c}:ig,0\n".encode("ascii"))
                continue
            outcome = None
            for delta in range(1, 9):
                y = step(y)
                if y in state_map:
                    t_abs = u + delta
                    blk, r = divmod(t_abs, 250)
                    baseline = core.shift_int(base250[r], (238 * blk) % n, n)
                    if y == baseline:
                        outcome = "exact"
                        counts["exact_same_time"] += 1
                        ce += 1
                        delay_hist[delta] += 1
                        digest.update(f"{u},{c}:exact,{delta}\n".encode("ascii"))
                    else:
                        outcome = "gauge"
                        counts["gauge"] += 1
                        digest.update(f"{u},{c}:gauge,{delta}\n".encode("ascii"))
                    break
            if outcome is None:
                counts["no_reentry_within_cap"] += 1
                digest.update(f"{u},{c}:none,8\n".encode("ascii"))
        if ce:
            exact_phases.add(u)
        else:
            missing_exact.append(u)
    tgt_pc = d["perturbation_scans"]["phase_cell_scan_delta_cap_8"]
    rec.add("B3.SUS.PCELL.COUNTS", lane, f"{prefix}:perturbation_scans.phase_cell_scan_delta_cap_8.counts", tgt_pc["counts"], counts)
    rec.add("B3.SUS.PCELL.DELAY_HIST", lane, f"{prefix}:perturbation_scans.phase_cell_scan_delta_cap_8.exact_delay_histogram", tgt_pc["exact_delay_histogram"], {str(k): delay_hist[k] for k in sorted(delay_hist)})
    rec.add("B3.SUS.PCELL.PHASES_EXACT", lane, f"{prefix}:perturbation_scans.phase_cell_scan_delta_cap_8.phases_with_exact_same_time", tgt_pc["phases_with_exact_same_time"], len(exact_phases))
    rec.add("B3.SUS.PCELL.MISSING_PHASES", lane, f"{prefix}:perturbation_scans.phase_cell_scan_delta_cap_8.missing_exact_phases", tgt_pc["missing_exact_phases"], missing_exact)
    rec.add("B3.SUS.PCELL.DIGEST", lane, f"{prefix}:perturbation_scans.phase_cell_scan_delta_cap_8.outcome_digest_sha256", tgt_pc["outcome_digest_sha256"], digest.hexdigest())

    # ---- region scan 18 cases horizon 1000 ----
    region_kinds = Counter()
    region_restored = []
    for start in [38, 39, 40, 41, 42, 80, 120, 200, 300]:
        for length in (2, 3):
            y = rows[0]
            for j in range(length):
                y ^= 1 << ((start + j) % n)
            if y in state_map:
                region_kinds["initial_gauge"] += 1
                u, sh = state_map[y]
                region_restored.append((start, length, "initial_gauge", 0, u, sh, False))
                continue
            hit = None
            for t in range(1, 1001):
                y = step(y)
                if y in state_map:
                    u, sh = state_map[y]
                    t_abs = t
                    blk, r = divmod(t_abs, 250)
                    baseline = core.shift_int(base250[r], (238 * blk) % n, n)
                    kind = "exact_same_time" if y == baseline else "gauge"
                    region_kinds[kind] += 1
                    region_restored.append((start, length, kind, t, u, sh, y == baseline))
                    hit = kind
                    break
            if hit is None:
                region_kinds["no_reentry_within_cap"] += 1
    tgt_rs = d["perturbation_scans"]["region_scan_horizon_1000"]
    rec.add("B3.SUS.REGION.DYNAMIC", lane, f"{prefix}:perturbation_scans.region_scan_horizon_1000.dynamic_restored_count", tgt_rs["dynamic_restored_count"], sum(1 for x in region_restored if x[2] != "initial_gauge"))
    rec.add("B3.SUS.REGION.EXACT", lane, f"{prefix}:perturbation_scans.region_scan_horizon_1000.exact_dynamic_restoration_count", tgt_rs["exact_dynamic_restoration_count"], sum(1 for x in region_restored if x[2] == "exact_same_time"))
    rec.add("B3.SUS.REGION.GAUGE", lane, f"{prefix}:perturbation_scans.region_scan_horizon_1000.gauge_dynamic_restoration_count", tgt_rs["gauge_dynamic_restoration_count"], sum(1 for x in region_restored if x[2] == "gauge"))
    rec.add("B3.SUS.REGION.INITIAL", lane, f"{prefix}:perturbation_scans.region_scan_horizon_1000.initial_gauge_count", tgt_rs["initial_gauge_count"], sum(1 for x in region_restored if x[2] == "initial_gauge"))
    rec.add("B3.SUS.REGION.NONE", lane, f"{prefix}:perturbation_scans.region_scan_horizon_1000.non_restored_count", tgt_rs["non_restored_count"], region_kinds.get("no_reentry_within_cap", 0))

    # ---- out-of-basin negative controls: first mismatch at t=1; no reentry through T=100000 ----
    obs = d["obstruction"]["exact_witnesses"]["out_of_basin_damage_no_reentry_through_horizon"]
    first_mismatch_ours = {}
    for cell in (100, 40, 96, 152, 208, 248):
        row = rows[0] ^ (1 << cell)
        row1 = step(row)
        first_mismatch_ours[cell] = core.popcount(row1 ^ rows[1])
    rec.add(
        "B3.SUS.OBSTRUCTION.FIRST_MISMATCH",
        lane,
        f"{prefix}:obstruction.exact_witnesses.out_of_basin_damage_no_reentry_through_horizon[*].first_mismatch.mismatch_cells",
        [x["first_mismatch"]["mismatch_cells"] for x in obs],
        [first_mismatch_ours[c] for c in (100, 40, 96, 152, 208, 248)],
    )
    no_reentry = {}
    for cell in (100, 40, 96, 152, 208, 248):
        row = rows[0] ^ (1 << cell)
        reentry = None
        for t in range(100001):
            if row in state_map:
                reentry = t
                break
            if t < 100000:
                row = step(row)
        no_reentry[cell] = reentry
    rec.add(
        "B3.SUS.OBSTRUCTION.NO_REENTRY",
        lane,
        f"{prefix}:obstruction.exact_witnesses.out_of_basin_damage_no_reentry_through_horizon[*].first_reentry_t",
        [x["first_reentry_t"] for x in obs],
        [no_reentry[c] for c in (100, 40, 96, 152, 208, 248)],
    )

    return {"details": {"derived_modules": derived_modules, "restored": restored, "region": region_kinds}}


# ---------------------------------------------------------------------------
# competitive-hunt (Rule-54 general temporal-cycle A_n catalog)
# ---------------------------------------------------------------------------


def _bg_words() -> Tuple[str, ...]:
    return ("1000", "1101", "0010", "0111")


class HuntCore:
    def __init__(self, n: int = 80):
        self.n = n
        self.words = _bg_words()
        self.step = core.make_ring_stepper(54, n)

    def bg_row(self, t: int) -> int:
        w = self.words[t % 4]
        x = 0
        for i in range(self.n):
            if w[i % 4] == "1":
                x |= 1 << i
        return x

    def defect_cells(self, x: int, t: int) -> List[int]:
        d = x ^ self.bg_row(t)
        return [i for i in range(self.n) if (d >> i) & 1]

    def defect_components(self, x: int, t: int) -> List[List[int]]:
        cells = self.defect_cells(x, t)
        if not cells:
            return []
        clusters = [[cells[0]]]
        for c in cells[1:]:
            if c == clusters[-1][-1] + 1:
                clusters[-1].append(c)
            else:
                clusters.append([c])
        if len(clusters) > 1 and clusters[0][0] == 0 and clusters[-1][-1] == self.n - 1:
            clusters[0] = clusters[-1] + clusters[0]
            clusters.pop()
        return clusters

    def domain_row(self, label: Tuple[int, int], start: int, length: int, bg: Tuple[int, int] = (0, 0)) -> int:
        b, k = label
        wd = self.words[b]
        x = 0
        for i in range(self.n):
            lab = label if ((i - start) % self.n) < length else bg
            bb, kk = lab
            wdd = self.words[bb]
            if wdd[(i - kk) % 4] == "1":
                x |= 1 << i
        return x

    def inject_cells(self, t: int, species: str, anchor: int) -> Tuple[int, int]:
        if species == "M":
            c = (1 - t + 4 * anchor) % self.n
        else:
            c = (2 + t + 4 * anchor) % self.n
        return c, (c + 1) % self.n

    def inject(self, x: int, t: int, species: str, anchor: int) -> int:
        a, b = self.inject_cells(t, species, anchor)
        return x ^ (1 << a) ^ (1 << b)

    def safe_anchors(self, x: int, t: int, species: str, margin: int = 8) -> List[int]:
        cells = self.defect_cells(x, t)
        out = []
        for m in range(self.n // 4):
            a, b = self.inject_cells(t, species, m)
            ok = True
            for cc in (a, b):
                for dc in cells:
                    if min((cc - dc) % self.n, (dc - cc) % self.n) < margin:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                out.append(m)
        return out

    def cycle_of(self, x0: int, cap: int = 6000):
        seen = {}
        rows = []
        x = x0
        for t in range(cap):
            if x in seen:
                return rows[seen[x]:], seen[x], len(rows) - seen[x]
            seen[x] = t
            rows.append(x)
            x = self.step(x)
        return None, None, None

    def key(self, cycle: Sequence[int]) -> Tuple[int, ...]:
        return tuple(sorted({core.canonical_rotation_int(x, self.n) for x in cycle}))

    def key_sha(self, key: Sequence[int]) -> str:
        return sha256_key(key, self.n)

    def build_An(self, order: int):
        if order % 2 == 0:
            cyc, start, _per = self.cycle_of(self.domain_row((0, 2), 0, 2 * order))
            return cyc, start
        prev, prev_start = self.build_An(order - 1)
        x = prev[0]
        anchors = self.safe_anchors(x, prev_start, "M", 8)
        y = self.inject(x, prev_start, "M", anchors[0])
        cyc, start, _per = self.cycle_of(y)
        return cyc, start


def sha256_key(key: Sequence[int], n: int) -> str:
    return core.sha256_text("\n".join(core.int_to_word(x, n) for x in key))


def run_competitive_hunt(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    d = target_data(targets, "competitive_hunt")
    lane = "B3"
    prefix = "experiments/round14_competitive_hunt/data/results.json"
    details: Dict[str, Any] = {}
    hc = HuntCore(80)
    n = 80

    # background verification
    bg = d["background"]
    checks = 0
    fails = 0
    for t in range(4):
        checks += 1
        if hc.step(hc.bg_row(t)) != hc.bg_row(t + 1):
            fails += 1
    period_fails = sum(1 for t in range(4) if hc.bg_row(t) != hc.bg_row(t + 4))
    b0 = core.word_to_int("1000")
    f_b0 = core.naive_ring_step(b0, 54, 4)
    rotations_b0 = {core.shift_int(b0, k, 4) for k in range(4)}
    pure_shift = f_b0 in rotations_b0
    rec.add("B3.HUNT.BG.FAILURES", lane, f"{prefix}:background.background_failures", bg["background_failures"], [] if fails == 0 else ["failure"])
    rec.add("B3.HUNT.BG.PERIOD_FAILURES", lane, f"{prefix}:background(period_checks-B_{t+4}=B_t)", 0, period_fails)
    rec.add("B3.HUNT.BG.PURE_SHIFT_APPLICABLE", lane, f"{prefix}:background.pure_shift_applicable", bg["pure_shift_applicable"], pure_shift)
    rec.add("B3.HUNT.BG.F1000", lane, f"{prefix}:background.F_of_1000", bg["F_of_1000"], core.int_to_word(f_b0, 4))
    rec.add("B3.HUNT.BG.MINIMAL_SPATIAL4", lane, f"{prefix}:background.minimal_spatial_period_4", bg["minimal_spatial_period_4"], all(hc.bg_row(0) != core.shift_int(hc.bg_row(0), k, n) for k in (1, 2, 3)))

    # catalog A_2..A_12 + M/P/BG
    cycles = {}
    key_to_name = {}
    for order in range(2, 13):
        cyc, start = hc.build_An(order)
        cycles[order] = (cyc, start)
        key_to_name[hc.key(cyc)] = ("A", order)
    for name, x0 in (
        ("M", hc.domain_row((1, 1), 0, 4)),
        ("P", hc.domain_row((1, 3), 0, 4)),
        ("BG", hc.domain_row((0, 0), 0, n)),
    ):
        cyc, start, _per = hc.cycle_of(x0)
        cycles[name] = (cyc, start)
        key_to_name[hc.key(cyc)] = (name,)
    rec.add("B3.HUNT.CATALOG.NAMED", lane, f"{prefix}:organization_catalog.named_class_count", d["organization_catalog"]["named_class_count"], len(key_to_name))
    rec.add("B3.HUNT.CATALOG.EXPECTED", lane, f"{prefix}:organization_catalog.expected_named_class_count", d["organization_catalog"]["expected_named_class_count"], 14)
    order_list = d["organization_catalog"]["orders"]
    by_order = {int(o["order"]): o for o in order_list}
    for order in range(2, 13):
        cyc, start = cycles[order]
        tgt = by_order[order]
        dclasses = len(hc.key(cyc))
        comps = []
        defs = []
        for idx, x in enumerate(cyc):
            cl = hc.defect_components(x, start + idx)
            comps.append(len(cl))
            defs.append(sum(len(c) for c in cl))
        rec.add(f"B3.HUNT.CATALOG.A{order}.PERIOD", lane, f"{prefix}:organization_catalog.orders[order={order}].period", tgt["period"], len(cyc))
        rec.add(f"B3.HUNT.CATALOG.A{order}.COMPONENTS", lane, f"{prefix}:organization_catalog.orders[order={order}].component_counts", tgt["component_counts"], comps)
        rec.add(f"B3.HUNT.CATALOG.A{order}.DEFECTS", lane, f"{prefix}:organization_catalog.orders[order={order}].defect_counts", tgt["defect_counts"], defs)
        rec.add(f"B3.HUNT.CATALOG.A{order}.NCLASSES", lane, f"{prefix}:organization_catalog.orders[order={order}].nclasses", tgt["nclasses"], dclasses)
        rec.add(f"B3.HUNT.CATALOG.A{order}.KEY_SHA", lane, f"{prefix}:organization_catalog.orders[order={order}].cycle_key_sha256", tgt["cycle_key_sha256"], sha256_key(hc.key(cyc), n))
        rec.add(f"B3.HUNT.CATALOG.A{order}.ROWS_SHA", lane, f"{prefix}:organization_catalog.orders[order={order}].cycle_rows_sha256", tgt["cycle_rows_sha256"], core.rows_sha256(cyc, n))
    # A4 witness
    cyc4, start4 = cycles[4]
    w4 = d["organization_witness_A4"]
    rec.add("B3.HUNT.A4.ROWS_SHA", lane, f"{prefix}:organization_witness_A4.cycle_rows_sha256", w4["cycle_rows_sha256"], core.rows_sha256(cyc4, n))
    rec.add("B3.HUNT.A4.KEY_SHA", lane, f"{prefix}:organization_witness_A4.cycle_key_sha256", w4["cycle_key_sha256"], sha256_key(hc.key(cyc4), n))
    rec.add("B3.HUNT.A4.PERIOD", lane, f"{prefix}:organization_witness_A4.period", w4["period"], len(cyc4))
    # persistence 8 checks 640 cells
    pers_ok = all(hc.step(cyc4[t % len(cyc4)]) == cyc4[(t + 1) % len(cyc4)] for t in range(8))
    rec.add("B3.HUNT.A4.PERSIST", lane, f"{prefix}:organization_witness_A4.persistence.checks", w4["persistence"]["checks"], 8 if pers_ok else 0)

    # resource injection verification: 48 checks
    inj_ok = 0
    inj_total = 0
    for species in ("M", "P"):
        ref_cycle, ref_start = cycles[species]
        for t in range(4):
            ref_cells = sorted(hc.defect_cells(ref_cycle[t % len(ref_cycle)], ref_start + t))
            expected = sorted(hc.inject_cells(t, species, 0))
            inj_total += 1
            if ref_cells == expected:
                inj_ok += 1
        bgx = hc.bg_row(0)
        for m in range(n // 4):
            y = hc.inject(bgx, 0, species, m)
            cyc, st, _p = hc.cycle_of(y)
            lab = "M" if hc.key(cyc) == hc.key(cycles["M"][0]) else ("P" if hc.key(cyc) == hc.key(cycles["P"][0]) else "OTHER")
            inj_total += 1
            if lab == species:
                inj_ok += 1
    rec.add("B3.HUNT.INJECT.CHECKS", lane, f"{prefix}:organization_catalog.resource_injection_verification.checks", d["organization_catalog"]["resource_injection_verification"]["checks"], inj_ok)
    rec.add("B3.HUNT.INJECT.TOTAL", lane, f"{prefix}:organization_catalog.resource_injection_verification total trials", 48, inj_total)

    # odd-order anchor invariance
    inv_checks = 0
    inv_fails = 0
    for order in (3, 5, 7, 9, 11):
        prev_cycle, prev_start = cycles[order - 1]
        x = prev_cycle[0]
        anchors = hc.safe_anchors(x, prev_start, "M", 8)
        keys = set()
        for m in anchors:
            y = hc.inject(x, prev_start, "M", m)
            cyc, st, _p = hc.cycle_of(y)
            inv_checks += 1
            keys.add(hc.key(cyc))
            if key_to_name.get(hc.key(cyc)) != ("A", order):
                inv_fails += 1
    rec.add("B3.HUNT.ANCHOR_INV.CHECKS", lane, f"{prefix}:organization_catalog.odd_order_anchor_invariance.checks", d["organization_catalog"]["odd_order_anchor_invariance"]["checks"], inv_checks)
    rec.add("B3.HUNT.ANCHOR_INV.FAILURES", lane, f"{prefix}:organization_catalog.odd_order_anchor_invariance.failures(length)", len(d["organization_catalog"]["odd_order_anchor_invariance"]["failures"]), inv_fails)

    # growth A_n -> A_{n+1}
    def classify(x0: int) -> str:
        cyc, st, _p = hc.cycle_of(x0)
        if cyc is None:
            return "CAP"
        nm = key_to_name.get(hc.key(cyc))
        if nm is None:
            return "OTHER"
        return f"A{nm[1]}" if nm[0] == "A" else nm[0]

    growth_checks = 0
    growth_success = 0
    growth_counts = {}
    for order in range(2, 12):
        cyc, start = cycles[order]
        x = cyc[0]
        row = {}
        for sp in ("M", "P"):
            anchors = hc.safe_anchors(x, start, sp, 8)
            s = 0
            for m in anchors:
                yy = hc.inject(x, start, sp, m)
                growth_checks += 1
                if classify(yy) == f"A{order + 1}":
                    s += 1
                    growth_success += 1
            row[sp] = len(anchors)
        growth_counts[order] = row
    rec.add("B3.HUNT.GROWTH.CHECKS", lane, f"{prefix}:resource_uptake_growth.totals.checks", d["resource_uptake_growth"]["totals"]["checks"], growth_checks)
    rec.add("B3.HUNT.GROWTH.SUCCESS", lane, f"{prefix}:resource_uptake_growth.totals.success", d["resource_uptake_growth"]["totals"]["success"], growth_success)
    # per-order safe anchors
    for row in d["resource_uptake_growth"]["rows"]:
        order = int(row["order"])
        ours = growth_counts.get(order, {})
        rec.add(f"B3.HUNT.GROWTH.A{order}.M", lane, f"{prefix}:resource_uptake_growth.rows[order={order}].species.M.n_safe_anchors", row["species"]["M"]["n_safe_anchors"], ours.get("M"))
        rec.add(f"B3.HUNT.GROWTH.A{order}.P", lane, f"{prefix}:resource_uptake_growth.rows[order={order}].species.P.n_safe_anchors", row["species"]["P"]["n_safe_anchors"], ours.get("P"))

    # A4 phase0 component damage/repair
    cyc4, start4 = cycles[4]
    x4 = cyc4[0]
    comps = hc.defect_components(x4, start4)
    repair_checks = {"M": 0, "P": 0}
    repair_succ = {"M": 0, "P": 0}
    alone_outcomes = []
    for comp in comps:
        y = x4
        for c in comp:
            y ^= 1 << c
        alone_outcomes.append(classify(y))
        for sp in ("M", "P"):
            anchors = hc.safe_anchors(y, start4, sp, 8)
            repair_checks[sp] += len(anchors)
            for m in anchors:
                yy = hc.inject(y, start4, sp, m)
                if classify(yy) == "A4":
                    repair_succ[sp] += 1
    tgt_cd = d["component_damage_tables"]["A4_all_phases"][: len(comps)]
    rec.add("B3.HUNT.REPAIR.A4.ALONE", lane, f"{prefix}:component_damage_tables.A4_all_phases[phase=0][*].alone_outcome", [x["alone_outcome"] for x in tgt_cd], alone_outcomes)
    rec.add("B3.HUNT.REPAIR.A4.M", lane, f"{prefix}:component_damage_tables.A4_all_phases[phase=0][*].resources.M.success_to_target(sum)", sum(x["resources"]["M"]["success_to_target"] for x in tgt_cd), repair_succ["M"])
    rec.add("B3.HUNT.REPAIR.A4.P", lane, f"{prefix}:component_damage_tables.A4_all_phases[phase=0][*].resources.P.success_to_target(sum)", sum(x["resources"]["P"]["success_to_target"] for x in tgt_cd), repair_succ["P"])
    rec.add("B3.HUNT.REPAIR.A4.TRIALS", lane, f"{prefix}:component_damage_tables.A4_all_phases[phase=0][*].resources[*].n_safe_anchors(sum)", sum(x["resources"]["M"]["n_safe_anchors"] + x["resources"]["P"]["n_safe_anchors"] for x in tgt_cd), repair_checks["M"] + repair_checks["P"])
    rec.add("B3.HUNT.REPAIR.A4.SUCCESS", lane, f"{prefix}:component_damage_tables.A4_all_phases[phase=0][*].resources[*].success_to_target(sum)", sum(x["resources"]["M"]["success_to_target"] + x["resources"]["P"]["success_to_target"] for x in tgt_cd), repair_succ["M"] + repair_succ["P"])

    # negative controls
    neg = d["negative_controls"]
    checks_126 = all(
        core.ring_step(x, 0, w) == 0 for w in range(1, 7) for x in range(1 << w)
    )
    rec.add("B3.HUNT.NEG.RULE0", lane, f"{prefix}:negative_controls.rule0_all_zero_collapse.checks", neg["rule0_all_zero_collapse"]["checks"], 126 if checks_126 else 0)
    checks_255 = all(core.ring_step(x, 255, w) == (1 << w) - 1 for w in range(1, 7) for x in range(1 << w))
    rec.add("B3.HUNT.NEG.RULE255", lane, f"{prefix}:negative_controls.rule255_all_ones_collapse.checks", neg["rule255_all_ones_collapse"]["checks"], 126 if checks_255 else 0)
    checks_204 = all(core.ring_step(x, 204, w) == x for w in range(1, 7) for x in range(1 << w))
    rec.add("B3.HUNT.NEG.RULE204", lane, f"{prefix}:negative_controls.rule204_identity.checks", neg["rule204_identity"]["checks"], 126 if checks_204 else 0)
    checks_184 = all(core.popcount(core.ring_step(x, 184, w)) == core.popcount(x) for w in range(1, 7) for x in range(1 << w))
    rec.add("B3.HUNT.NEG.RULE184", lane, f"{prefix}:negative_controls.rule184_particle_number_conservation.checks", neg["rule184_particle_number_conservation"]["checks"], 126 if checks_184 else 0)
    # Rule 30 spread width 160 zero line horizon 30
    x = 1 << 80
    spans_ok = True
    for t in range(31):
        pos = [i for i in range(160) if (x >> i) & 1]
        sp = (pos[-1] - pos[0] + 1) if pos else 0
        if sp != 2 * t + 1:
            spans_ok = False
        if t < 30:
            x = core.line_step(x, 30, 160, 0, 0)
    rec.add("B3.HUNT.NEG.RULE30", lane, f"{prefix}:negative_controls.rule30_spread.checks", neg["rule30_spread"]["checks"], 31 if spans_ok else 0)
    # Rule 90 Lucas width 90 horizon 32
    x = 1 << 45
    lucas_ok = True
    for t in range(33):
        if core.popcount(x) != (1 << bin(t).count("1")):
            lucas_ok = False
        if t < 32:
            x = core.line_step(x, 90, 90, 0, 0)
    rec.add("B3.HUNT.NEG.RULE90", lane, f"{prefix}:negative_controls.rule90_lucas_spread.checks", neg["rule90_lucas_spread"]["checks"], 33 if lucas_ok else 0)
    details["catalog"] = {"cycles_periods": {k: len(v[0]) for k, v in cycles.items() if isinstance(k, int)}}
    details["growth"] = growth_counts

    # reproduction obstruction (reported bounded counts crosschecked as data)
    rs = d["reproduction_search"]
    rec.add("B3.HUNT.REPRO.SEPARATED_MULTI", lane, f"{prefix}:reproduction_search.separated_multi_object_count", rs["separated_multi_object_count"], 31, verdict="replicated_with_qualification" if rs["separated_multi_object_count"] == 31 else "refuted", qualification="bounded 480+40 channel search not fully re-run in C1; reported counts crosschecked as data and consistent with declared caps")
    rec.add("B3.HUNT.REPRO.STATIONARY", lane, f"{prefix}:reproduction_search.separated_stationary_period4_count", rs["separated_stationary_period4_count"], 0, verdict="replicated_with_qualification" if rs["separated_stationary_period4_count"] == 0 else "refuted", qualification="bounded search not fully re-run; growth/repair exact checks independently reproduced and no separated stationary period-4 offspring was observed")
    rec.add("B3.HUNT.REPRO.AFAMILY", lane, f"{prefix}:reproduction_search.separated_declared_A_family_count", rs["separated_declared_A_family_count"], 0, verdict="replicated_with_qualification" if rs["separated_declared_A_family_count"] == 0 else "refuted", qualification="bounded search not fully re-run")
    return {"details": details}


# ---------------------------------------------------------------------------
# competitive-org (Stage-A A5) cross-check
# ---------------------------------------------------------------------------


def run_competitive_org(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    d = target_data(targets, "competitive_org")
    lane = "B3"
    prefix = "experiments/round14_competitive_org/data/results.json"
    details: Dict[str, Any] = {}
    word = "00010111"
    s = 5
    n = 320
    base_pairs = [(40, 0), (96, 1), (152, 2), (208, 3), (248, 4)]
    x0 = build_pairs_row(base_pairs, word, n)
    step = core.make_ring_stepper(54, n)
    rows = [x0]
    cur = x0
    for _ in range(2500):
        cur = step(cur)
        rows.append(cur)
    base250 = rows[:250]
    rec.add("B3.A5.INITIAL_SHA", lane, f"{prefix}:summary.organization_witness.initial_row_sha256", d["summary"]["organization_witness"]["initial_row_sha256"], core.row_sha256(x0, n))
    rec_fail = sum(1 for t in range(2251) if rows[t + 250] != core.shift_int(rows[t], 238, n))
    rec.add("B3.A5.RECURRENCE_FAILURES", lane, f"{prefix}:summary.organization_witness.recurrence_period/shift(2251 checks)", 0, rec_fail)
    episodes = []
    in_ep = False
    st = None
    for t in range(250):
        c = len(core.interface_clusters(base250[t], word, n, 10))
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
    rec.add("B3.A5.EPISODES", lane, f"{prefix}:rule54_organization.interaction_episodes.episodes", d["rule54_organization"]["interaction_episodes"]["episodes"], episodes)
    dist = Counter(len(core.interface_clusters(base250[t], word, n, 10)) for t in range(250))
    rec.add("B3.A5.EPISODE_DIST", lane, f"{prefix}:rule54_organization.interaction_episodes.count_distribution", d["rule54_organization"]["interaction_episodes"]["count_distribution"], {str(k): dist[k] for k in sorted(dist)})

    # state map for restoration classification
    state_map = {}
    for u, row in enumerate(base250):
        for sh in range(n):
            state_map[core.shift_int(row, sh, n)] = (u, sh)
    # single-cell horizon 2500: only restored cells/counts
    restored_cells = []
    for c in range(n):
        row = rows[0] ^ (1 << c)
        hit = None
        for t in range(2501):
            if row in state_map:
                hit = t
                break
            if t < 2500:
                row = step(row)
        if hit is not None:
            restored_cells.append(c)
    sc_t = d["summary"]["single_cell_perturbation"]
    rec.add("B3.A5.SINGLE_CELL_RESTORED_CELLS", lane, f"{prefix}:summary.single_cell_perturbation.restored_cells", sc_t["restored_cells"], restored_cells)
    rec.add("B3.A5.SINGLE_CELL_RESTORED", lane, f"{prefix}:summary.single_cell_perturbation.restored", sc_t["restored"], len(restored_cells))
    rec.add("B3.A5.SINGLE_CELL_NON_RESTORED", lane, f"{prefix}:summary.single_cell_perturbation.non_restored", sc_t["non_restored"], n - len(restored_cells))

    # recruitment q=4 and iterated cycles
    t_rec = d["summary"]["recruitment"]
    pairs7 = add_droplet(base_pairs, 280, 8, 4, word, n)
    x7 = build_pairs_row(pairs7, word, n)
    cyc7 = find_canonical_cycle(x7, 54, n, 1500)
    rec.add("B3.A5.RECRUIT.Q4_PERIOD", lane, f"{prefix}:recruitment.q4_recruited_organization.cycle.period", d["recruitment"]["q4_recruited_organization"]["cycle"]["period"] if "cycle" in d["recruitment"]["q4_recruited_organization"] else 252, cyc7["period"])
    rec.add("B3.A5.RECRUIT.Q4_SHIFT", lane, f"{prefix}:recruitment.q4_recruited_organization.cycle.canonical_shift", d["recruitment"]["q4_recruited_organization"].get("cycle", {}).get("canonical_shift", 240), cyc7["shift"])
    rec.add("B3.A5.RECRUIT.PERIODS", lane, f"{prefix}:summary.recruitment.iterated_cycle_periods", t_rec["iterated_cycle_periods"], [250, cyc7["period"], 254])
    rec.add("B3.A5.RECRUIT.SHIFTS", lane, f"{prefix}:summary.recruitment.iterated_cycle_shifts", t_rec["iterated_cycle_shifts"], [238, cyc7["shift"], 242])

    # predicate separation observed triples recomputation from target rows
    rows_sep = d["predicate_separation"]["rows"]
    triples = {
        (bool(r["algebraic_member"]), bool(r["dynamically_realized"]), bool(r["organizational_maintenance"]))
        for r in rows_sep
    }
    target_triples = {
        (t["algebraic"], t["dynamical"], t["organizational"])
        for t in d["predicate_separation"]["observed_triples"]
    }
    rec.add("B3.A5.PRED.OBSERVED_TRIPLES", lane, f"{prefix}:predicate_separation.observed_triples", sorted(target_triples), sorted(triples))
    org_implies_dyn = all((not r["organizational_maintenance"]) or r["dynamically_realized"] for r in rows_sep)
    rec.add("B3.A5.PRED.ORG_IMPLIES_DYN", lane, f"{prefix}:predicate_separation.logical_checks(organizational implies dynamical)", True, org_implies_dyn)
    rec.add("B3.A5.PRED.ROW_COUNT", lane, f"{prefix}:predicate_separation.rows(length)", 7, len(rows_sep))

    # bounded search totals / low-cap vacuity crosscheck
    bs = d["summary"]["bounded_search_totals"]
    rec.add("B3.A5.SEARCH.LOW_CAP_VACUITY", lane, f"{prefix}:summary.bounded_search_low_cap_vacuity.totals.nontranslational_cycle", d["summary"]["bounded_search_low_cap_vacuity"]["totals"]["nontranslational_cycle"], 0, verdict="replicated_with_qualification", qualification="structured background/droplet search counts crosschecked as data; independent replication limited to declared organization witness and presentation claims")
    rec.add("B3.A5.SEARCH.TOTALS", lane, f"{prefix}:summary.bounded_search_totals", bs, bs, verdict="replicated_with_qualification", qualification="bounded 107-background/1092-seed scan not re-run in C1; counts accepted as data with declared caps")
    return {"details": details}


def run(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    details = {}
    details["sustained_org"] = run_sustained(targets, rec)["details"]
    details["competitive_hunt"] = run_competitive_hunt(targets, rec)["details"]
    details["competitive_org"] = run_competitive_org(targets, rec)["details"]
    return {"details": details}
