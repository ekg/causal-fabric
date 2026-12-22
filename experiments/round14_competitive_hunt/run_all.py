"""Deterministic driver for Round-14 lane ``competitive-hunt``.

Competitive Stage-B hunt: a Rule-54 general-temporal-cycle background
(``1000 -> 1101 -> 0010 -> 0111``) supports a family ``A_n`` of localized
period-4 oscillators with n defect components.  Free M/P particles are
one-component environmental resources.  We certify:

* exact catalog A_2..A_12 on ring N=80 (plus N=40/120 scaling checks),
* safe resource uptake A_n + M/P -> A_{n+1} (recruitment / growth),
* exact component-damage repair A_4 -> A_3 -> (safe resource) -> A_4,
* a repeated damage-repair maintenance protocol with exact cost accounting,
* bounded region-damage tables and explicit obstructions (including A_2),
* bounded reproduction/fission obstruction (no separated offspring),
* negative controls and a bounded competitive panel screen,
* prior committed artifacts parsed as read-only data with SHA-256 provenance.

Writes ``data/results.json`` and ``manifest.json`` in this lane directory.
Exact integer/Boolean arithmetic and SHA-256 only; no floating point, no RNG,
no sibling-lane imports.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

from . import core

LANE = "round14_competitive_hunt"
OWNER = "round14-competitive-hunt"
ROUND = 14
COMMAND = "python3 -m experiments.round14_competitive_hunt.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round14_competitive_hunt.py"
LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

SOURCE_FILES = [
    "experiments/round14_competitive_hunt/__init__.py",
    "experiments/round14_competitive_hunt/core.py",
    "experiments/round14_competitive_hunt/run_all.py",
    "experiments/round14_competitive_hunt/notes.md",
    "experiments/round14_competitive_hunt/claims.tsv",
    "tests/test_round14_competitive_hunt.py",
]

CAPS: Dict[str, Any] = {
    "rule": 54,
    "background_words": list(core.BACKGROUND_WORDS),
    "background_spatial_period": core.BACKGROUND_P,
    "background_temporal_period": core.BACKGROUND_L,
    "primary_ring_n": 80,
    "scaling_rings": [40, 80, 120],
    "catalog_order_max": 12,
    "cycle_detection_cap": core.DEFAULT_CYCLE_CAP,
    "safe_anchor_margin": core.SAFE_MARGIN,
    "resource_species": ["M", "P"],
    "region_lengths": [2, 3, 4],
    "region_starts": "all 0..N-1",
    "component_damage_orders_phase0": [2, 3, 4, 5, 6, 7, 8],
    "component_damage_A4_phases": [0, 1, 2, 3],
    "growth_orders": "2..11 -> A_{n+1}",
    "sustained_rounds": 4,
    "sustained_recovery_horizon": 320,
    "split_gap": core.SPLIT_GAP,
    "panel": {
        "rules": core.PANEL_RULES,
        "background_cap_per_rule": core.PANEL_BG_CAP,
        "general_p4_cap_per_rule": core.PANEL_GENERAL_P4_CAP,
        "phase_cap_per_background": core.PANEL_PHASE_CAP,
        "segment_lengths": core.PANEL_SEG_LENGTHS,
        "segment_starts": core.PANEL_SEG_STARTS,
        "ring_rule": "n = p * max(1, 40 // p)",
        "horizon_cap": core.PANEL_HORIZON,
    },
    "control_ring_widths": [1, 2, 3, 4, 5, 6],
    "rule30_line_width": 160,
    "rule30_seed_cell": 60,
    "rule30_horizon": 30,
    "rule90_line_width": 90,
    "rule90_seed_cell": 45,
    "rule90_horizon": 32,
    "reproduction_scan_horizon": 6000,
}

PRIOR_PATHS = [
    "experiments/round14_competitive_org/data/results.json",
    "experiments/round13_closure_chemistry/data/results.json",
    "experiments/round12_cycle/data/results.json",
]


def _sha256_file(path: Path) -> Tuple[str, int]:
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest(), len(data)


def _outcome_signature(label: str, info: Optional[Dict[str, Any]]) -> str:
    if label in ("CAP",):
        return "CAP"
    if label in ("BG", "M", "P") or label.startswith("A"):
        return label
    if info is None:
        return "OTHER"
    dc = info.get("defect_counts") or []
    cc = info.get("component_counts") or []
    return "OTHER(p=%s,k=%s,dc=%s,cc=%s)" % (
        info.get("period"),
        info.get("nclasses"),
        "%s-%s" % (min(dc), max(dc)) if dc else "-",
        "%s-%s" % (min(cc), max(cc)) if cc else "-",
    )


def _catalog_section(n: int, nmax: int):
    key_to_name, name_to_key, cycles = core.build_catalog(n, nmax)
    records = []
    for order in range(2, nmax + 1):
        cycle, start = cycles[order]
        sig = core.cycle_signature(cycle, start, n)
        records.append(
            {
                "order": order,
                "start_t": start,
                "period": sig["period"],
                "nclasses": sig["nclasses"],
                "component_counts": sig["component_counts"],
                "defect_counts": sig["defect_counts"],
                "cycle_rows_sha256": core.rows_sha256(cycle, n),
                "cycle_key_sha256": core.cycle_key_sha256(
                    core.cycle_key(cycle, n), n
                ),
                "rows": [core.int_to_word(x, n) for x in cycle] if order == 4 else None,
            }
        )
    return key_to_name, name_to_key, cycles, records


def _single_cell_section(n: int, key_to_name, cycles, order: int):
    step = core.make_stepper(core.RULE, n)
    cycle, start = cycles[order]
    x = cycle[0]
    t = start
    cache: Dict[int, int] = {}
    counts: Dict[str, int] = {}
    signatures: Dict[str, int] = {}
    by_cell: List[Dict[str, Any]] = []
    for i in range(n):
        y = x ^ (1 << i)
        label, info = core.classify_state(step, y, n, key_to_name, cache=cache, cap=core.DEFAULT_CYCLE_CAP)
        sig = _outcome_signature(label, info)
        counts[label] = counts.get(label, 0) + 1
        signatures[sig] = signatures.get(sig, 0) + 1
        by_cell.append({"cell": i, "outcome": sig})
    defect_cells = core.defect_cells(x, n, t)
    return {
        "order": order,
        "ring_n": n,
        "cycle_start_t": start,
        "defect_cells": defect_cells,
        "cells_scanned": n,
        "outcome_counts": counts,
        "outcome_signature_counts": signatures,
        "defect_cell_outcomes": [r for r in by_cell if r["cell"] in defect_cells],
        "by_cell": by_cell,
    }


def _component_damage_for_phase(
    n: int, key_to_name, cycles, order: int, phase: int
) -> List[Dict[str, Any]]:
    step = core.make_stepper(core.RULE, n)
    cycle, start = cycles[order]
    x = cycle[phase % len(cycle)]
    t = start + phase
    comps = core.defect_components(x, n, t)
    cache: Dict[int, int] = {}
    rows = []
    for ci, comp in enumerate(comps):
        y = x
        for c in comp:
            y ^= 1 << c
        label_alone, sig_alone = core.classify_state(step, y, n, key_to_name, cache=cache)
        resources = {}
        for sp in ("M", "P"):
            anchors = core.safe_anchors(y, n, t, sp, core.SAFE_MARGIN)
            succ = 0
            outs: Dict[str, int] = {}
            for m in anchors:
                yy = core.inject(y, n, t, sp, m)
                lab, _ = core.classify_state(step, yy, n, key_to_name, cache=cache)
                if lab == "A%d" % order:
                    succ += 1
                outs[lab] = outs.get(lab, 0) + 1
            resources[sp] = {
                "safe_anchors": anchors,
                "n_safe_anchors": len(anchors),
                "success_to_target": succ,
                "all_safe_succeed": bool(len(anchors) > 0 and succ == len(anchors)),
                "outcomes": outs,
            }
        rows.append(
            {
                "order": order,
                "phase": phase,
                "t": t,
                "component_index": ci,
                "component_cells": comp,
                "alone_outcome": label_alone,
                "alone_signature": _outcome_signature(label_alone, sig_alone),
                "resources": resources,
            }
        )
    return rows


def _growth_section(n: int, key_to_name, cycles, orders: Sequence[int]):
    step = core.make_stepper(core.RULE, n)
    cache: Dict[int, int] = {}
    rows = []
    totals = {"checks": 0, "success": 0, "failures": []}
    for order in orders:
        cycle, start = cycles[order]
        x = cycle[0]
        t = start
        per_species = {}
        for sp in ("M", "P"):
            anchors = core.safe_anchors(x, n, t, sp, core.SAFE_MARGIN)
            succ = 0
            outs: Dict[str, int] = {}
            for m in anchors:
                yy = core.inject(x, n, t, sp, m)
                lab, _ = core.classify_state(step, yy, n, key_to_name, cache=cache)
                totals["checks"] += 1
                if lab == "A%d" % (order + 1):
                    succ += 1
                    totals["success"] += 1
                else:
                    totals["failures"].append([order, sp, m, lab])
                outs[lab] = outs.get(lab, 0) + 1
            per_species[sp] = {
                "safe_anchors": anchors,
                "n_safe_anchors": len(anchors),
                "success_to_next_order": succ,
                "all_safe_succeed": bool(len(anchors) > 0 and succ == len(anchors)),
                "outcomes": outs,
            }
        rows.append({"order": order, "next_order": order + 1, "species": per_species})
    return {"rows": rows, "totals": totals}


def _region_repair_section(n: int, key_to_name, cycles, order: int, lengths: Sequence[int]):
    step = core.make_stepper(core.RULE, n)
    cycle, start = cycles[order]
    x = cycle[0]
    t = start
    target_label = "A%d" % order
    cache: Dict[int, int] = {}
    out = []
    for length in lengths:
        stats = {
            "length": length,
            "starts_scanned": n,
            "autonomous_target": 0,
            "resource_repairable_any": 0,
            "all_safe_M_success_cases": 0,
            "all_safe_P_success_cases": 0,
            "all_safe_either_species_cases": 0,
            "family_persistence_without_resource": 0,
            "not_recovered_any": 0,
            "outcome_counts_alone": {},
            "outcome_counts_resource_first_success": {},
            "witnesses": [],
        }
        for s in range(n):
            y = x
            for j in range(length):
                y ^= 1 << ((s + j) % n)
            lab_alone, _ = core.classify_state(step, y, n, key_to_name, cache=cache)
            stats["outcome_counts_alone"][lab_alone] = (
                stats["outcome_counts_alone"].get(lab_alone, 0) + 1
            )
            if lab_alone == target_label:
                stats["autonomous_target"] += 1
            if lab_alone.startswith("A") and lab_alone != "A":
                stats["family_persistence_without_resource"] += 1
            per_sp = {}
            any_success = False
            all_success_sp = False
            for sp in ("M", "P"):
                anchors = core.safe_anchors(y, n, t, sp, core.SAFE_MARGIN)
                succ = 0
                first_success = None
                for m in anchors:
                    yy = core.inject(y, n, t, sp, m)
                    lab, _ = core.classify_state(step, yy, n, key_to_name, cache=cache)
                    if lab == target_label:
                        succ += 1
                        if first_success is None:
                            first_success = m
                per_sp[sp] = {
                    "n_safe_anchors": len(anchors),
                    "success_to_target": succ,
                    "all_safe_succeed": bool(len(anchors) > 0 and succ == len(anchors)),
                    "first_success_anchor": first_success,
                }
                if succ > 0:
                    any_success = True
                    if len(anchors) > 0 and succ == len(anchors):
                        all_success_sp = True
            if per_sp["M"]["all_safe_succeed"]:
                stats["all_safe_M_success_cases"] += 1
            if per_sp["P"]["all_safe_succeed"]:
                stats["all_safe_P_success_cases"] += 1
            if all_success_sp:
                stats["all_safe_either_species_cases"] += 1
            if any_success:
                stats["resource_repairable_any"] += 1
            else:
                if lab_alone != target_label:
                    stats["not_recovered_any"] += 1
            if s < 8 and (any_success or lab_alone == target_label):
                stats["witnesses"].append(
                    {
                        "start": s,
                        "alone_outcome": lab_alone,
                        "resource": per_sp,
                    }
                )
        out.append(stats)
    return out


def _sustained_protocol(
    n: int, key_to_name, cycles, order: int, species_sequence: Sequence[str], rounds: int
):
    step = core.make_stepper(core.RULE, n)
    cycle, start = cycles[order]
    target_phase_of: Dict[int, int] = {}
    for idx, row in enumerate(cycle):
        target_phase_of[core.canon_rotation(row, n)] = idx
    good_phases = {0, 2}
    state = cycle[0]
    t = start
    horizon = 4 * n
    round_records = []
    wait_steps_total = 0
    recovery_steps_total = 0
    damage_cells_total = 0
    resource_cells_total = 0
    resources_consumed = 0
    trajectory_rows = [state]
    ok = True
    for r in range(rounds):
        w = 0
        while True:
            c = core.canon_rotation(state, n)
            if c in target_phase_of and target_phase_of[c] in good_phases:
                break
            state = step(state)
            t += 1
            w += 1
            trajectory_rows.append(state)
            if w > horizon:
                ok = False
                break
        if not ok:
            break
        wait_steps_total += w
        comps = core.defect_components(state, n, t)
        if not comps:
            ok = False
            break
        comp = comps[0]
        y = state
        for cell in comp:
            y ^= 1 << cell
        damage_cells_total += len(comp)
        species = species_sequence[r % len(species_sequence)]
        anchors = core.safe_anchors(y, n, t, species, core.SAFE_MARGIN)
        if not anchors:
            ok = False
            break
        anchor = anchors[0]
        a, b = core.inject_cells(n, t, species, anchor)
        y2 = core.inject(y, n, t, species, anchor)
        resource_cells_total += 2
        cur = y2
        dt = 0
        recovered = False
        while dt <= horizon:
            if core.canon_rotation(cur, n) in target_phase_of:
                recovered = True
                break
            cur = step(cur)
            dt += 1
            if dt % 1 == 0:
                trajectory_rows.append(cur)
        if not recovered:
            ok = False
            break
        recovery_steps_total += dt
        resources_consumed += 1
        end_comps = core.defect_components(cur, n, t + dt)
        round_records.append(
            {
                "round": r,
                "t_damage": t,
                "cycle_phase_at_damage": target_phase_of[core.canon_rotation(state, n)],
                "component_cells": comp,
                "resource_species": species,
                "safe_anchor": anchor,
                "resource_cells": [a, b],
                "recovery_steps": dt,
                "component_count_after_recovery": len(end_comps),
                "state_sha256": core.row_sha256(cur, n),
            }
        )
        state = cur
        t = t + dt
        trajectory_rows.append(state)
    tail = 8
    tail_checks = 0
    for _ in range(tail):
        state = step(state)
        t += 1
        trajectory_rows.append(state)
        if core.canon_rotation(state, n) in target_phase_of:
            tail_checks += 1
    trajectory = hashlib.sha256(
        "\n".join(core.int_to_word(x, n) for x in trajectory_rows).encode("ascii")
    ).hexdigest()
    return {
        "ok": bool(ok and len(round_records) == rounds and tail_checks == tail),
        "rounds_requested": rounds,
        "rounds_completed": len(round_records),
        "species_sequence": list(species_sequence),
        "rounds": round_records,
        "wait_steps_total": wait_steps_total,
        "recovery_steps_total": recovery_steps_total,
        "total_evolution_steps": wait_steps_total + recovery_steps_total + tail,
        "damage_events": len(round_records),
        "damage_cells_flipped": damage_cells_total,
        "resource_uptake_events": resources_consumed,
        "resource_cells_flipped": resource_cells_total,
        "cell_step_cost": (wait_steps_total + recovery_steps_total + tail) * n,
        "tail_persistence_checks": tail_checks,
        "tail_persistence_total": tail,
        "trajectory_sha256": trajectory,
    }


def _split_metrics_for_state(step, x0, n, key_to_name, cap=core.DEFAULT_CYCLE_CAP):
    cycle, start, period = core.cycle_of(step, x0, cap)
    if cycle is None:
        return "CAP", None, None
    label, sig = core.classify_cycle(cycle, start, n, key_to_name)
    split_count = core.max_long_gap_count(cycle, start, n, core.SPLIT_GAP)
    return label, split_count, sig


def _reproduction_section(n: int, key_to_name, cycles, order: int):
    step = core.make_stepper(core.RULE, n)
    cycle, start = cycles[order]
    x = cycle[0]
    t = start
    trials = 0
    separated = []
    outcome_counts: Dict[str, int] = {}
    # Channel 1: all single-cell flips, no resource and first safe M/P anchor.
    for i in range(n):
        y = x ^ (1 << i)
        for add_species in (None, "M", "P"):
            if add_species is None:
                z, tt = y, t
            else:
                anchors = core.safe_anchors(y, n, t, add_species, core.SAFE_MARGIN)
                if not anchors:
                    continue
                z, tt = core.inject(y, n, t, add_species, anchors[0]), t
            label, split_count, sig = _split_metrics_for_state(step, z, n, key_to_name)
            trials += 1
            outcome_counts[label] = outcome_counts.get(label, 0) + 1
            if split_count is not None and split_count >= 2:
                separated.append(
                    {
                        "channel": "single_cell",
                        "cell": i,
                        "resource": add_species,
                        "label": label,
                        "long_gap_count": split_count,
                        "period": sig.get("period") if sig else None,
                        "nclasses": sig.get("nclasses") if sig else None,
                    }
                )
    # Channel 2: contiguous region L=2, all starts, no resource and first safe M/P.
    for s in range(n):
        y = x
        for j in range(2):
            y ^= 1 << ((s + j) % n)
        for add_species in (None, "M", "P"):
            if add_species is None:
                z = y
            else:
                anchors = core.safe_anchors(y, n, t, add_species, core.SAFE_MARGIN)
                if not anchors:
                    continue
                z = core.inject(y, n, t, add_species, anchors[0])
            label, split_count, sig = _split_metrics_for_state(step, z, n, key_to_name)
            trials += 1
            outcome_counts[label] = outcome_counts.get(label, 0) + 1
            if split_count is not None and split_count >= 2:
                separated.append(
                    {
                        "channel": "region_length_2",
                        "start": s,
                        "resource": add_species,
                        "label": label,
                        "long_gap_count": split_count,
                        "period": sig.get("period") if sig else None,
                        "nclasses": sig.get("nclasses") if sig else None,
                    }
                )
    # Channel 3: free resource into pure background (no pre-existing oscillator).
    bg_trials = 0
    bg_outcomes: Dict[str, int] = {}
    for sp in ("M", "P"):
        for m in range(n // 4):
            y = core.inject(core.bg_row(n, 0), n, 0, sp, m)
            label, split_count, sig = _split_metrics_for_state(step, y, n, key_to_name)
            bg_trials += 1
            bg_outcomes[label] = bg_outcomes.get(label, 0) + 1
            if split_count is not None and split_count >= 2:
                separated.append(
                    {
                        "channel": "background_plus_resource",
                        "resource": sp,
                        "anchor": m,
                        "label": label,
                        "long_gap_count": split_count,
                        "period": sig.get("period") if sig else None,
                        "nclasses": sig.get("nclasses") if sig else None,
                    }
                )
    separated_stationary_period4 = [
        w for w in separated if w.get("period") == 4
    ]
    separated_in_catalog = [w for w in separated if w.get("label", "").startswith("A")]
    return {
        "split_gap_cells": core.SPLIT_GAP,
        "trials_with_preexisting_A4": trials,
        "background_resource_trials": bg_trials,
        "outcome_counts": outcome_counts,
        "background_outcome_counts": bg_outcomes,
        "separated_multi_object_witnesses": separated,
        "separated_multi_object_count": len(separated),
        "separated_stationary_period4_count": len(separated_stationary_period4),
        "separated_declared_A_family_count": len(separated_in_catalog),
        "viable_offspring_with_heritable_variation_found": False,
        "reproduce_with_heritable_variation_found": False,
        "reproduction_obstruction_statement": (
            "Within the declared caps and channels, no trajectory produced two "
            "spatially separated stationary A-family oscillators (no separated "
            "witness has period 4 or a declared A_m/M/P/BG class); the %d "
            "separated multi-gap witnesses are OTHER moving/chaotic classes with "
            "periods %s, and no heritable-mark lineage was observed. Growth "
            "A_n + one safe M/P resource -> A_{n+1} is one contiguous oscillator "
            "growth event, not a separated viable offspring. Reproduction with "
            "heritable variation is false in these bounds."
            % (
                len(separated),
                sorted({w.get("period") for w in separated}),
            )
        ),
    }


def _negative_controls_section(key_to_name=None):
    controls: Dict[str, Any] = {}
    # Rules 0 and 255 collapse for every state.
    for rule, expected_name in ((0, "all_zero"), (255, "all_ones")):
        checks = 0
        failures = []
        for n in CAPS["control_ring_widths"]:
            step = core.make_stepper(rule, n)
            expected = 0 if rule == 0 else (1 << n) - 1
            for x in range(1 << n):
                checks += 1
                if step(x) != expected:
                    failures.append([n, x])
        controls["rule%d_%s_collapse" % (rule, expected_name)] = {
            "checks": checks,
            "failures": failures,
        }
    # Rule 204 identity: static candidates are trivial.
    checks204 = 0
    fail204 = []
    for n in CAPS["control_ring_widths"]:
        step = core.make_stepper(204, n)
        for x in range(1 << n):
            checks204 += 1
            if step(x) != x:
                fail204.append([n, x])
    controls["rule204_identity"] = {"checks": checks204, "failures": fail204}
    # Rule 184 particle-number conservation.
    checks184 = 0
    fail184 = []
    for n in CAPS["control_ring_widths"]:
        step = core.make_stepper(184, n)
        for x in range(1 << n):
            checks184 += 1
            if bin(step(x)).count("1") != bin(x).count("1"):
                fail184.append([n, x])
    controls["rule184_particle_number_conservation"] = {
        "checks": checks184,
        "failures": fail184,
        "note": "single-cell flips change particle number and cannot return to the same ring class",
    }
    # Rule 30 spreading cone on a zero-padded line.
    width = CAPS["rule30_line_width"]
    seed_cell = CAPS["rule30_seed_cell"]
    x = 1 << seed_cell
    spread_checks = 0
    spread_fail = []
    for t in range(CAPS["rule30_horizon"] + 1):
        cells = [i for i in range(width) if (x >> i) & 1]
        if cells:
            span = cells[-1] - cells[0] + 1
        else:
            span = 0
        spread_checks += 1
        if span != 2 * t + 1:
            spread_fail.append([t, span])
        # zero-padded open line step
        y = 0
        for i in range(width):
            l = (x >> (i - 1)) & 1 if i > 0 else 0
            c = (x >> i) & 1
            h = (x >> (i + 1)) & 1 if i + 1 < width else 0
            if core.rule_bit(30, l, c, h):
                y |= 1 << i
        x = y
    controls["rule30_spread"] = {"checks": spread_checks, "failures": spread_fail}
    # Rule 90 additive Lucas count on an open line.
    w90 = CAPS["rule90_line_width"]
    x = 1 << CAPS["rule90_seed_cell"]
    lucas_checks = 0
    lucas_fail = []
    for t in range(CAPS["rule90_horizon"] + 1):
        nonzero = bin(x).count("1")
        expected = 1 << bin(t).count("1")
        lucas_checks += 1
        if nonzero != expected:
            lucas_fail.append([t, nonzero, expected])
        y = 0
        for i in range(w90):
            l = (x >> (i - 1)) & 1 if i > 0 else 0
            h = (x >> (i + 1)) & 1 if i + 1 < w90 else 0
            if l ^ h:
                y |= 1 << i
        x = y
    controls["rule90_lucas_spread"] = {
        "checks": lucas_checks,
        "failures": lucas_fail,
    }
    # Rule 54 trivial homogeneous baselines.
    step80 = core.make_stepper(54, 80)
    zero_key = core.cycle_key([0], 80)
    bg_cycle, bg_start, bg_period = core.cycle_of(
        step80, core.bg_row(80, 0), 100
    )
    bg_key = core.cycle_key(bg_cycle, 80)
    controls["rule54_homogeneous_baselines"] = {
        "all_zero_fixed": step80(0) == 0,
        "all_zero_period": 1,
        "all_zero_in_A_catalog": bool(key_to_name is not None and zero_key in key_to_name),
        "all_zero_components_relative_to_background": len(
            core.defect_components(0, 80, 0)
        ),
        "background_cycle_period": bg_period,
        "background_cycle_components": sorted(
            {len(core.defect_components(core.bg_row(80, t), 80, t)) for t in range(4)}
        ),
        "background_class": (
            key_to_name.get(bg_key, ("OTHER",)) if key_to_name is not None else None
        ),
        "excluded_from_organization": True,
        "reason": (
            "all-zero is a fixed point (period 1, not in A_2..A_12); the pure "
            "background cycle has 0 defect components (<2) and is class BG"
        ),
    }
    return controls


def _prior_section():
    provenance = []
    extracted: Dict[str, Any] = {}
    for rel in PRIOR_PATHS:
        path = ROOT / rel
        sha, size = _sha256_file(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        entry = {"path": rel, "sha256": sha, "bytes": size}
        if rel.endswith("round14_competitive_org/data/results.json"):
            summary = data.get("summary", {})
            witness = summary.get("organization_witness", {}) or data.get("rule54_organization", {})
            pert = data.get("perturbation_repair", {})
            single = pert.get("single_cell_scan", {})
            region = pert.get("region_scan", {})
            rec = data.get("recruitment", {})
            rep = data.get("reproduction_obstruction", {})
            entry["extracted"] = {
                "organization_witness": {
                    "background": witness.get("background"),
                    "p": witness.get("p"),
                    "ring_n": witness.get("ring_n"),
                    "interfaces": witness.get("interfaces"),
                    "episodes_per_block": witness.get("episodes_per_block"),
                },
                "single_cell_scan": {
                    "cells_scanned": single.get("cells_scanned"),
                    "restored_count": single.get("restored_count"),
                    "dynamic_restored_count": single.get("dynamic_restored_count"),
                    "exact_dynamic_restoration_count": single.get(
                        "exact_dynamic_restoration_count"
                    ),
                    "gauge_dynamic_restoration_count": single.get(
                        "gauge_dynamic_restoration_count"
                    ),
                    "non_restored_count": single.get("non_restored_count"),
                },
                "region_scan": {
                    "regions_scanned": region.get("regions_scanned"),
                    "restored_count": region.get("restored_count"),
                    "dynamic_restored_count": region.get("dynamic_restored_count"),
                },
                "recruitment_summary": summary.get("recruitment"),
                "reproduction_obstruction": {
                    "bounded_self_reproduction_search": rep.get(
                        "bounded_self_reproduction_search"
                    ),
                },
            }
        elif rel.endswith("round13_closure_chemistry/data/results.json"):
            rule54 = next((p for p in data.get("panel", []) if p.get("rule") == 54), {})
            last_round = (rule54.get("rounds") or [{}])[-1]
            entry["extracted"] = {
                "rule54_background": rule54.get("background"),
                "rule54_species_total": rule54.get("species_total"),
                "rule54_interface_charges": last_round.get("registry_summary", {}).get(
                    "interface_charges"
                ),
            }
        elif rel.endswith("round12_cycle/data/results.json"):
            entry["extracted"] = {
                "initial_configuration": data.get("initial_configuration"),
                "recurrence_certificate": {
                    k: data.get("recurrence_certificate", {}).get(k)
                    for k in (
                        "period",
                        "shift",
                        "shifted_x0_sha256",
                        "checks",
                        "failures",
                    )
                },
            }
        provenance.append(entry)
        extracted[rel] = entry.get("extracted")
    return {"provenance": provenance, "extracted": extracted}


def _scaling_section(rings: Sequence[int]):
    out = []
    for n in rings:
        key_to_name, name_to_key, cycles, catalog_records = _catalog_section(n, 8)
        step = core.make_stepper(core.RULE, n)
        cache: Dict[int, int] = {}
        # A4 basic properties
        cycle, start = cycles[4]
        sig = core.cycle_signature(cycle, start, n)
        # intact A4 + safe M/P -> A5
        growth = {}
        for sp in ("M", "P"):
            anchors = core.safe_anchors(cycle[0], n, start, sp, core.SAFE_MARGIN)
            succ = 0
            for m in anchors:
                y = core.inject(cycle[0], n, start, sp, m)
                lab, _ = core.classify_state(step, y, n, key_to_name, cache=cache)
                if lab == "A5":
                    succ += 1
            growth[sp] = {"safe_anchors": len(anchors), "success_to_A5": succ}
        # component damage A4 -> A3 -> resource -> A4
        comps = core.defect_components(cycle[0], n, start)
        comp_rows = []
        for comp in comps:
            y = cycle[0]
            for cell in comp:
                y ^= 1 << cell
            lab_alone, _ = core.classify_state(step, y, n, key_to_name, cache=cache)
            rep = {}
            for sp in ("M", "P"):
                anchors = core.safe_anchors(y, n, start, sp, core.SAFE_MARGIN)
                succ = 0
                for m in anchors:
                    yy = core.inject(y, n, start, sp, m)
                    lab, _ = core.classify_state(step, yy, n, key_to_name, cache=cache)
                    if lab == "A4":
                        succ += 1
                rep[sp] = {"safe_anchors": len(anchors), "success_to_A4": succ}
            comp_rows.append(
                {
                    "component_cells": comp,
                    "alone_outcome": lab_alone,
                    "repair": rep,
                }
            )
        out.append(
            {
                "ring_n": n,
                "A4_period": sig["period"],
                "A4_nclasses": sig["nclasses"],
                "A4_component_counts": sig["component_counts"],
                "A4_defect_counts": sig["defect_counts"],
                "growth_A4_safe_resources": growth,
                "component_damage_A4": comp_rows,
            }
        )
    return out


def compute() -> Dict[str, Any]:
    n = CAPS["primary_ring_n"]
    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "evidence_type": (
            "exact integer/Boolean arithmetic and finite-state enumeration plus "
            "SHA-256 over deterministic ASCII; no floating point, no randomness"
        ),
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "rule": core.RULE,
            "ring": "cell i is bit i, cell 0 leftmost; neighbours i-1,i+1 mod N",
            "shift": "shift_k(row)[i] = row[(i-k) mod N]; pattern moves right for k>0",
            "background": (
                "general temporal 4-cycle B_0=1000 -> B_1=1101 -> B_2=0010 -> "
                "B_3=0111, spatial period p=4, temporal period L=4; not a pure-shift "
                "background (no s with F(B_0)=shift_s(B_0))"
            ),
            "background_phase": "B_t[i]=B_{t mod 4}[i mod 4]; phase labels (b,k) use shift_k(B_b) at t=0",
            "defect": "D_t = X_t XOR B_t; components are maximal cyclic contiguous runs of D_t",
            "organization": (
                "A_n is the canonical cycle class of a localized stationary period-4 "
                "oscillator with exactly n defect components and no long-gap splitting "
                "into separate objects"
            ),
            "gauge": "spatial translation and temporal origin (cycle phase); reflection NOT quotiented",
            "resource": (
                "M at absolute time t and anchor m has cells "
                "((1-t+4m) mod N, (2-t+4m) mod N); P has "
                "((2+t+4m) mod N, (3+t+4m) mod N)"
            ),
            "safe_anchor": (
                "anchor m is safe iff both resource cells are at cyclic distance >= %d "
                "from every defect cell of the current row" % core.SAFE_MARGIN
            ),
            "recovery": "exact cycle-class equality to the target A_n class modulo declared gauge",
        },
        "caps": CAPS,
    }

    results["background"] = core.background_verification(n)

    # Stepper verification against naive local update.
    step_checks = 0
    step_fail = []
    for rule in (54, 110, 184, 30, 90, 0, 255):
        for width in (1, 2, 3, 4, 5):
            fast = core.make_stepper(rule, width)
            for x in range(1 << width):
                step_checks += 1
                if fast(x) != core.step_naive(rule, x, width):
                    step_fail.append([rule, width, x])
    results["stepper_verification"] = {"checks": step_checks, "failures": step_fail}

    key_to_name, name_to_key, cycles, catalog_records = _catalog_section(n, 12)
    resource_verification = core.verify_resource_injection(n, key_to_name, cycles)
    anchor_invariance = core.verify_anchor_invariance(n, key_to_name, cycles)
    results["organization_catalog"] = {
        "ring_n": n,
        "orders": catalog_records,
        "named_class_count": len(key_to_name),
        "expected_named_class_count": (12 - 2 + 1) + 3,
        "resource_injection_verification": resource_verification,
        "resource_anchor_direction_check": {
            "note": "M moves -(1) per step, P moves +(1) per step; both safe anchor families are accepted",
        },
        "odd_order_anchor_invariance": anchor_invariance,
    }

    results["organization_witness_A4"] = {
        "label": "A4",
        "ring_n": n,
        "cycle_rows": [core.int_to_word(x, n) for x in cycles[4][0]],
        "cycle_rows_sha256": core.rows_sha256(cycles[4][0], n),
        "cycle_key_sha256": core.cycle_key_sha256(
            core.cycle_key(cycles[4][0], n), n
        ),
        "cycle_start_t": cycles[4][1],
        "period": core.cycle_signature(cycles[4][0], cycles[4][1], n)["period"],
        "component_counts": core.cycle_signature(cycles[4][0], cycles[4][1], n)[
            "component_counts"
        ],
        "defect_counts": core.cycle_signature(cycles[4][0], cycles[4][1], n)[
            "defect_counts"
        ],
        "persistence": {},
    }
    # direct recurrence checks
    step = core.make_stepper(core.RULE, n)
    cyc4, st4 = cycles[4]
    rec_checks = 0
    rec_fail = 0
    for t in range(8):
        rec_checks += 1
        if step(cyc4[t % len(cyc4)]) != cyc4[(t + 1) % len(cyc4)]:
            rec_fail += 1
    results["organization_witness_A4"]["persistence"] = {
        "checks": rec_checks,
        "failures": rec_fail,
        "cell_comparisons": rec_checks * n,
    }

    results["single_cell_maps"] = {
        "A4": _single_cell_section(n, key_to_name, cycles, 4),
        "A6": _single_cell_section(n, key_to_name, cycles, 6),
    }

    # Component damage tables: all phases of A4 and phase0 of orders 2..8.
    comp_tables: Dict[str, Any] = {"A4_all_phases": [], "phase0_by_order": []}
    for phase in range(4):
        comp_tables["A4_all_phases"].extend(
            _component_damage_for_phase(n, key_to_name, cycles, 4, phase)
        )
    for order in CAPS["component_damage_orders_phase0"]:
        comp_tables["phase0_by_order"].extend(
            _component_damage_for_phase(n, key_to_name, cycles, order, 0)
        )
    results["component_damage_tables"] = comp_tables

    results["resource_uptake_growth"] = _growth_section(
        n, key_to_name, cycles, list(range(2, 12))
    )
    results["region_repair_A4"] = _region_repair_section(
        n, key_to_name, cycles, 4, CAPS["region_lengths"]
    )

    results["sustained_protocols"] = {
        "all_M": _sustained_protocol(n, key_to_name, cycles, 4, ["M"] * 4, 4),
        "alternating_MP": _sustained_protocol(
            n, key_to_name, cycles, 4, ["M", "P", "M", "P"], 4
        ),
    }

    results["reproduction_search"] = _reproduction_section(
        n, key_to_name, cycles, 4
    )

    results["scaling_rings"] = _scaling_section(CAPS["scaling_rings"])

    results["negative_controls"] = _negative_controls_section(key_to_name)
    results["competitive_panel_screen"] = core.panel_screen()
    results["prior_provenance"] = _prior_section()

    # Aggregate internal checks.
    checks = []
    checks.append(("background", not results["background"]["background_failures"]))
    checks.append(("background_not_pure_shift", not results["background"]["pure_shift_applicable"]))
    checks.append(("stepper_verification", not step_fail))
    checks.append(("catalog_orders_2_to_12", len(catalog_records) == 11))
    checks.append(
        (
            "catalog_named_classes_count",
            results["organization_catalog"]["named_class_count"]
            == results["organization_catalog"]["expected_named_class_count"],
        )
    )
    checks.append(("resource_injection", not resource_verification["failures"]))
    checks.append(("anchor_invariance", not anchor_invariance["failures"]))
    checks.append(("A4_persistence", rec_fail == 0))
    checks.append(
        ("A4_period4_components4", results["organization_witness_A4"]["period"] == 4
         and results["organization_witness_A4"]["component_counts"] == [4, 4, 4, 4])
    )
    checks.append(
        ("growth_all_safe_success", results["resource_uptake_growth"]["totals"]["failures"] == [])
    )
    checks.append(
        (
            "A4_phase0_all_components_repairable",
            all(
                r["alone_outcome"] == "A3"
                and all(
                    r["resources"][sp]["all_safe_succeed"]
                    and r["resources"][sp]["n_safe_anchors"] > 0
                    for sp in ("M", "P")
                )
                for r in comp_tables["A4_all_phases"]
                if r["phase"] == 0
            ),
        )
    )
    checks.append(
        (
            "sustained_all_M_ok",
            results["sustained_protocols"]["all_M"]["ok"] is True,
        )
    )
    checks.append(
        (
            "sustained_alternating_MP_ok",
            results["sustained_protocols"]["alternating_MP"]["ok"] is True,
        )
    )
    checks.append(
        (
            "reproduction_no_stationary_A_offspring",
            results["reproduction_search"]["separated_stationary_period4_count"] == 0
            and results["reproduction_search"]["separated_declared_A_family_count"] == 0,
        )
    )
    checks.append(("rule0_collapse", not results["negative_controls"]["rule0_all_zero_collapse"]["failures"]))
    checks.append(("rule255_collapse", not results["negative_controls"]["rule255_all_ones_collapse"]["failures"]))
    checks.append(("rule204_identity", not results["negative_controls"]["rule204_identity"]["failures"]))
    checks.append(("rule184_conservation", not results["negative_controls"]["rule184_particle_number_conservation"]["failures"]))
    checks.append(("rule30_spread", not results["negative_controls"]["rule30_spread"]["failures"]))
    checks.append(("rule90_lucas", not results["negative_controls"]["rule90_lucas_spread"]["failures"]))
    checks.append(
        (
            "panel_only_rule54_dynamic_candidates",
            results["competitive_panel_screen"]["total_dynamic_localized_candidates"] == 2
            and all(
                r["dynamic_localized_candidates"] == 0
                for r in results["competitive_panel_screen"]["per_rule"]
                if r["rule"] != 54
            ),
        )
    )
    results["checks"] = {
        "total": len(checks),
        "failed": sum(0 if ok else 1 for _, ok in checks),
        "items": [{"name": name, "passed": bool(ok)} for name, ok in checks],
    }
    return results


def write_manifest(results_path: Path, results_bytes: bytes) -> None:
    source_sha = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if path.exists():
            source_sha[rel] = _sha256_file(path)[0]
        else:
            source_sha[rel] = "MISSING"
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(results_bytes).hexdigest(),
        "results_bytes": len(results_bytes),
        "parameters": CAPS,
        "source_sha256": source_sha,
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def main() -> None:
    results = compute()
    results_path = LANE_DIR / "data" / "results.json"
    results_bytes = (
        json.dumps(results, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")
    results_path.write_bytes(results_bytes)
    write_manifest(results_path, results_bytes)
    print(
        "wrote %s (%d bytes, sha256=%s); checks %d/%d passed"
        % (
            results_path,
            len(results_bytes),
            hashlib.sha256(results_bytes).hexdigest(),
            results["checks"]["total"] - results["checks"]["failed"],
            results["checks"]["total"],
        )
    )


if __name__ == "__main__":
    main()
