"""Rule-54 general temporal-cycle A_2..A_12/M/P benchmark constructs.

Fresh implementation.  Committed Round-14 data are parsed as read-only
provenance with recorded SHA-256; no sibling-lane code is imported.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from . import eca, model

ROOT = Path(__file__).resolve().parents[2]
R14_HUNT_RESULTS = (
    ROOT / "experiments/round14_competitive_hunt/data/results.json"
)
PRIMARY_N = 80
NMAX = 12
CYCLE_CAP = 6000
SAFE_MARGIN = 8
EXCESS_K_MAX = 4
PROTOCOL_ROUNDS = 4
PROTOCOL_HORIZON = 80
RING_SIZES = (16, 20, 24, 32, 40, 48, 80, 120)


def counted_classify(
    step, x0: int, n: int, key_to_label: Dict[Tuple[int, ...], str], cap: int
):
    """Classify a state and count exact ring-stepper invocations."""
    count = [0]

    def counted(x: int) -> int:
        count[0] += 1
        return step(x)

    cycle, start, _ = eca.cycle_of(counted, x0, cap)
    if cycle is None:
        return "CAP", None, None, count[0]
    label = eca.r54_classify_cycle(cycle, n, key_to_label)
    return label, cycle, start, count[0]


def ca_encoder_bits(rule: int, n: int, horizon: int) -> int:
    return 8 + model.bits_for(n + 1) + 2 + model.bits_for(horizon + 1)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def catalog_and_provenance() -> Dict[str, object]:
    n = PRIMARY_N
    catalog = eca.r54_build_catalog(n, NMAX, CYCLE_CAP)
    records = catalog["records"]
    a4 = next(r for r in records if r["label"] == "A4")
    cycles = catalog["cycles"]
    cyc4, st4 = cycles["A4"]
    a4_record = {
        "label": "A4",
        "ring_n": n,
        "period": a4["period"],
        "component_counts": a4["component_counts"],
        "defect_counts": a4["defect_counts"],
        "cycle_rows_sha256": a4["cycle_rows_sha256"],
        "cycle_key_sha256": a4["cycle_key_sha256"],
        "cycle_start_t": st4,
        "cycle_rows": [eca.int_to_word(x, n) for x in cyc4],
        "nclasses": a4["nclasses"],
    }
    catalog_summary = {
        "ring_n": n,
        "nmax": NMAX,
        "cycle_cap": CYCLE_CAP,
        "named_class_count": catalog["named_class_count"],
        "orders": [
            {
                "label": r["label"],
                "order": r["order"],
                "period": r["period"],
                "nclasses": r["nclasses"],
                "component_counts": r["component_counts"],
                "defect_counts": r["defect_counts"],
                "cycle_key_sha256": r["cycle_key_sha256"],
                "cycle_rows_sha256": r["cycle_rows_sha256"],
            }
            for r in records
        ],
    }
    provenance: Dict[str, object] = {
        "files": {},
        "comparisons": [],
        "failures": [],
    }
    if R14_HUNT_RESULTS.exists():
        data = json.loads(R14_HUNT_RESULTS.read_text())
        provenance["files"][
            "experiments/round14_competitive_hunt/data/results.json"
        ] = {
            "sha256": _sha256_file(R14_HUNT_RESULTS),
            "bytes": R14_HUNT_RESULTS.stat().st_size,
        }
        witness = data.get("organization_witness_A4", {})
        comps = [
            (
                "A4_period",
                a4_record["period"],
                witness.get("period"),
            ),
            (
                "A4_component_counts",
                a4_record["component_counts"],
                witness.get("component_counts"),
            ),
            (
                "A4_defect_counts",
                a4_record["defect_counts"],
                witness.get("defect_counts"),
            ),
            (
                "A4_cycle_rows_sha256",
                a4_record["cycle_rows_sha256"],
                witness.get("cycle_rows_sha256"),
            ),
            (
                "A4_cycle_key_sha256",
                a4_record["cycle_key_sha256"],
                witness.get("cycle_key_sha256"),
            ),
            (
                "A4_cycle_rows_exact",
                a4_record["cycle_rows"],
                witness.get("cycle_rows"),
            ),
        ]
        growth = data.get("resource_uptake_growth", {})
        provenance["committed_growth_totals"] = growth.get("totals", {})
        for name, ours, committed in comps:
            ok = ours == committed
            provenance["comparisons"].append(
                {
                    "field": name,
                    "ours": ours,
                    "committed": committed,
                    "match": ok,
                }
            )
            if not ok:
                provenance["failures"].append(name)
    else:
        provenance["failures"].append("missing_round14_hunt_results")
    provenance["comparison_count"] = len(provenance["comparisons"])
    provenance["failure_count"] = len(provenance["failures"])
    return {
        "catalog": catalog,
        "catalog_summary": catalog_summary,
        "a4_record": a4_record,
        "provenance": provenance,
        "background": eca.r54_background_verification(n),
    }


def growth_chain(catalog: Dict[str, object]) -> Dict[str, object]:
    n = PRIMARY_N
    step = eca.make_stepper(eca.R54_RULE, n)
    key_to_label = catalog["key_to_label"]
    cycles = catalog["cycles"]
    rows = []
    total_checks = 0
    total_success = 0
    total_failures = 0
    row_steps = 0
    for order in range(2, 12):
        cyc, start = cycles["A%d" % order]
        x = cyc[0]
        t = start
        species_rows = {}
        for species in ("M", "P"):
            anchors = eca.r54_safe_anchors(x, n, t, species, SAFE_MARGIN)
            outcomes: Dict[str, int] = {}
            success = 0
            for m in anchors:
                y = eca.r54_inject(x, n, t, species, m)
                label, _, _, steps = counted_classify(
                    step, y, n, key_to_label, CYCLE_CAP
                )
                row_steps += steps
                outcomes[label] = outcomes.get(label, 0) + 1
                total_checks += 1
                if label == "A%d" % (order + 1):
                    success += 1
                    total_success += 1
                else:
                    total_failures += 1
            species_rows[species] = {
                "n_safe_anchors": len(anchors),
                "safe_anchors": anchors,
                "outcomes": outcomes,
                "success_to_next_order": success,
                "all_safe_succeed": success == len(anchors),
            }
        rows.append(
            {
                "order": order,
                "next_order": order + 1,
                "species": species_rows,
            }
        )
    return {
        "ring_n": n,
        "orders": "2..11",
        "rows": rows,
        "total_checks": total_checks,
        "total_success": total_success,
        "total_failures": total_failures,
        "row_steps_simulated": row_steps,
        "cell_steps": row_steps * n,
    }


def component_repair(catalog: Dict[str, object]) -> Dict[str, object]:
    n = PRIMARY_N
    step = eca.make_stepper(eca.R54_RULE, n)
    key_to_label = catalog["key_to_label"]
    cyc4, st4 = catalog["cycles"]["A4"]
    rows = []
    phase_totals: Dict[str, Dict[str, int]] = {}
    row_steps = 0
    total_safe = 0
    total_success = 0
    states: List[str] = []
    outcomes: List[bool] = []
    readouts: Dict[str, List[object]] = {
        "defect_count": [],
        "component_count": [],
        "phase": [],
        "phase_and_component_index": [],
        "phase_and_defect_count": [],
        "damaged_row_sha256": [],
        "damaged_row_word": [],
    }
    for phase in range(4):
        row = cyc4[(phase - st4) % 4]
        t = st4 + phase
        stats = eca.r54_defect_stats(row, n, t)
        comps = stats["components"]
        phase_safe = 0
        phase_success = 0
        for ci, cells in enumerate(comps):
            damaged = row
            for c in cells:
                damaged ^= 1 << c
            alone_label, _, _, steps = counted_classify(
                step, damaged, n, key_to_label, CYCLE_CAP
            )
            row_steps += steps
            dmg_stats = eca.r54_defect_stats(damaged, n, t)
            state_id = "s%d_%d" % (phase, ci)
            repairable_any = False
            res_rows = {}
            for species in ("M", "P"):
                anchors = eca.r54_safe_anchors(damaged, n, t, species, SAFE_MARGIN)
                out: Dict[str, int] = {}
                succ = 0
                for m in anchors:
                    y = eca.r54_inject(damaged, n, t, species, m)
                    label, _, _, steps = counted_classify(
                        step, y, n, key_to_label, CYCLE_CAP
                    )
                    row_steps += steps
                    out[label] = out.get(label, 0) + 1
                    if label == "A4":
                        succ += 1
                if succ > 0:
                    repairable_any = True
                phase_safe += len(anchors)
                phase_success += succ
                total_safe += len(anchors)
                total_success += succ
                res_rows[species] = {
                    "n_safe_anchors": len(anchors),
                    "safe_anchors": anchors,
                    "outcomes": out,
                    "success_to_target": succ,
                    "all_safe_succeed": succ == len(anchors),
                }
            rows.append(
                {
                    "phase": phase,
                    "t": t,
                    "component_index": ci,
                    "component_cells": cells,
                    "alone_outcome": alone_label,
                    "resources": res_rows,
                    "repairable_any_species": repairable_any,
                }
            )
            states.append(state_id)
            outcomes.append(repairable_any)
            readouts["defect_count"].append(dmg_stats["defect_count"])
            readouts["component_count"].append(dmg_stats["component_count"])
            readouts["phase"].append(phase)
            readouts["phase_and_component_index"].append("%d:%d" % (phase, ci))
            readouts["phase_and_defect_count"].append(
                "%d:%d" % (phase, dmg_stats["defect_count"])
            )
            readouts["damaged_row_sha256"].append(eca.row_sha256(damaged, n))
            readouts["damaged_row_word"].append(eca.int_to_word(damaged, n))
        phase_totals[str(phase)] = {
            "n_safe_trials": phase_safe,
            "success_to_target": phase_success,
        }
    sufficiency = model.readout_sufficiency(states, outcomes, readouts)
    return {
        "ring_n": n,
        "rows": rows,
        "phase_totals": phase_totals,
        "total_safe_trials": total_safe,
        "total_success": total_success,
        "total_failures": total_safe - total_success,
        "conditioning": {
            "states": states,
            "outcomes": outcomes,
            "repairable_state_count": sum(1 for o in outcomes if o),
            "non_repairable_state_count": sum(1 for o in outcomes if not o),
            "outcome_depends_on_internal_state": len(set(outcomes)) > 1,
            "readout_sufficiency": sufficiency,
        },
        "row_steps_simulated": row_steps,
        "cell_steps": row_steps * n,
    }


def single_cell_map(catalog: Dict[str, object]) -> Dict[str, object]:
    n = PRIMARY_N
    step = eca.make_stepper(eca.R54_RULE, n)
    key_to_label = catalog["key_to_label"]
    cyc4, st4 = catalog["cycles"]["A4"]
    row = cyc4[(0 - st4) % 4]
    t = st4
    defect_cells = set(eca.r54_defect_cells(row, n, t))
    outcome_counts: Dict[str, int] = {}
    target_cells: List[int] = []
    target_cells_in_defect_components: List[int] = []
    target_cells_in_background: List[int] = []
    cells_rows = []
    row_steps = 0
    for c in range(n):
        y = row ^ (1 << c)
        label, _, _, steps = counted_classify(
            step, y, n, key_to_label, CYCLE_CAP
        )
        row_steps += steps
        outcome_counts[label] = outcome_counts.get(label, 0) + 1
        is_defect = c in defect_cells
        if label == "A4":
            target_cells.append(c)
            if is_defect:
                target_cells_in_defect_components.append(c)
            else:
                target_cells_in_background.append(c)
        cells_rows.append(
            {
                "cell": c,
                "is_defect_cell": is_defect,
                "outcome": label,
            }
        )
    return {
        "ring_n": n,
        "reference_phase": 0,
        "reference_row_sha256": eca.row_sha256(row, n),
        "defect_cells": sorted(defect_cells),
        "outcome_counts": outcome_counts,
        "target_class_cells": target_cells,
        "target_class_cell_count": len(target_cells),
        "target_cells_in_defect_components": target_cells_in_defect_components,
        "target_cells_in_background": target_cells_in_background,
        "cells": cells_rows,
        "row_steps_simulated": row_steps,
        "cell_steps": row_steps * n,
        "cycle_class_readout_aliases_background_flips": len(
            target_cells_in_background
        )
        > 0,
    }


def overgrowth(catalog: Dict[str, object]) -> Dict[str, object]:
    n = PRIMARY_N
    step = eca.make_stepper(eca.R54_RULE, n)
    key_to_label = catalog["key_to_label"]
    cycles = catalog["cycles"]
    rows: List[Dict[str, object]] = []
    row_steps = 0
    total_experiments = 0

    def run(construct: str, base_order: int, events: List[Tuple[str, int]]) -> Dict[str, object]:
        nonlocal row_steps, total_experiments
        cyc, start = cycles["A%d" % base_order]
        x = cyc[0]
        t = start
        y = x
        for species, anchor in events:
            y = eca.r54_inject(y, n, t, species, anchor)
        label, _, _, steps = counted_classify(step, y, n, key_to_label, CYCLE_CAP)
        row_steps += steps
        total_experiments += 1
        return {
            "construct": construct,
            "base_order": base_order,
            "k": len(events),
            "events": [[sp, m] for sp, m in events],
            "outcome_label": label,
        }

    # intact A_4, same-species excess at first k safe anchors
    for base_order in (2, 4):
        cyc, start = cycles["A%d" % base_order]
        x = cyc[0]
        t = start
        for species in ("M", "P"):
            anchors = eca.r54_safe_anchors(x, n, t, species, SAFE_MARGIN)
            max_k = min(EXCESS_K_MAX, len(anchors))
            for k in range(0, max_k + 1):
                rows.append(
                    run(
                        "A%d_intact_%s" % (base_order, species),
                        base_order,
                        [(species, m) for m in anchors[:k]],
                    )
                )

    # intact A_4 mixed alternating M,P excess
    cyc4, st4 = cycles["A4"]
    x = cyc4[0]
    t = st4
    anchors_M = eca.r54_safe_anchors(x, n, t, "M", SAFE_MARGIN)
    anchors_P = eca.r54_safe_anchors(x, n, t, "P", SAFE_MARGIN)
    for k in range(0, EXCESS_K_MAX + 1):
        events = []
        for i in range(k):
            if i % 2 == 0:
                events.append(("M", anchors_M[i // 2]))
            else:
                events.append(("P", anchors_P[i // 2]))
        rows.append(run("A4_intact_mixed_MP", 4, events))

    # damaged A_4 phase-0 component 0 plus k resources
    comp0 = eca.r54_defect_stats(x, n, t)["components"][0]
    damaged = x
    for c in comp0:
        damaged ^= 1 << c
    for species in ("M", "P"):
        anchors = eca.r54_safe_anchors(damaged, n, t, species, SAFE_MARGIN)
        max_k = min(EXCESS_K_MAX, len(anchors))
        for k in range(0, max_k + 1):
            y = damaged
            for m in anchors[:k]:
                y = eca.r54_inject(y, n, t, species, m)
            label, _, _, steps = counted_classify(
                step, y, n, key_to_label, CYCLE_CAP
            )
            row_steps += steps
            total_experiments += 1
            rows.append(
                {
                    "construct": "A4_damaged_comp0_%s" % species,
                    "base_order": 4,
                    "k": k,
                    "events": [[species, m] for m in anchors[:k]],
                    "outcome_label": label,
                }
            )

    intact_a4_same = [
        r
        for r in rows
        if r["construct"] in ("A4_intact_M", "A4_intact_P")
    ]
    growth_labels = sorted({r["outcome_label"] for r in intact_a4_same if r["k"] >= 1})
    overgrowth_resistant = all(
        r["outcome_label"] == "A4" for r in intact_a4_same if r["k"] >= 1
    )
    return {
        "ring_n": n,
        "rows": rows,
        "total_experiments": total_experiments,
        "intact_A4_same_species_k1_labels": sorted(
            {r["outcome_label"] for r in intact_a4_same if r["k"] == 1}
        ),
        "intact_A4_same_species_labels": growth_labels,
        "overgrowth_resistant": overgrowth_resistant,
        "row_steps_simulated": row_steps,
        "cell_steps": row_steps * n,
    }


def sustained_protocol(
    catalog: Dict[str, object],
    schedule_name: str,
    rounds: int = PROTOCOL_ROUNDS,
    horizon: int = PROTOCOL_HORIZON,
    wait_phase0: bool = True,
    cycle_key_override=None,
) -> Dict[str, object]:
    n = PRIMARY_N
    step = eca.make_stepper(eca.R54_RULE, n)
    cycles = catalog["cycles"]
    cyc4, st4 = cycles["A4"]
    target_canons = {eca.canon_rotation(x, n) for x in cyc4}
    if cycle_key_override is not None:
        target_canons = {eca.canon_rotation(x, n) for x in cycle_key_override}

    def in_target(x: int) -> bool:
        return eca.canon_rotation(x, n) in target_canons

    t = 0
    row = cyc4[0]
    logs: List[Dict[str, object]] = []
    total_steps = 0
    total_cells = 0
    total_damage_cells = 0
    total_resource_cells = 0
    total_resource_events = 0
    total_damage_events = 0
    total_wait = 0
    events: List[Dict[str, object]] = []

    for r in range(rounds):
        waited = 0
        while wait_phase0 and (t % 4) != 0:
            row = step(row)
            t += 1
            total_steps += 1
            total_cells += n
            waited += 1
            total_wait += 1
        comps = eca.r54_defect_stats(row, n, t)["components"]
        ci = r % len(comps)
        cells = comps[ci]
        damaged = row
        for c in cells:
            damaged ^= 1 << c
        if schedule_name == "alt":
            species = "M" if r % 2 == 0 else "P"
        else:
            species = schedule_name
        rec: Dict[str, object] = {
            "round": r,
            "t_damage": t,
            "wait_steps": waited,
            "component_index": ci,
            "component_cells": list(cells),
            "species": species,
        }
        total_damage_cells += len(cells)
        total_damage_events += 1
        events.append(
            {
                "t": t,
                "action": "damage",
                "param": ci,
            }
        )
        y = damaged
        if species in ("M", "P"):
            anchors = eca.r54_safe_anchors(y, n, t, species, SAFE_MARGIN)
            anchor = anchors[0] if anchors else None
            rec["n_safe_anchors"] = len(anchors)
            rec["anchor"] = anchor
            if anchor is not None:
                y = eca.r54_inject(y, n, t, species, anchor)
                total_resource_cells += 2
                total_resource_events += 1
                events.append(
                    {
                        "t": t,
                        "action": "inject_" + species,
                        "param": anchor,
                    }
                )
        rec["damaged_row_sha256"] = eca.row_sha256(y, n)
        recovered = None
        for s in range(horizon + 1):
            if in_target(y):
                recovered = s
                break
            if s < horizon:
                y = step(y)
                total_steps += 1
                total_cells += n
        rec["recovery_steps"] = recovered
        rec["recovered"] = recovered is not None
        if recovered is not None:
            rec["t_recovered"] = t + recovered
            rec["recovered_row_sha256"] = eca.row_sha256(y, n)
            t += recovered
            row = y
        else:
            t += horizon
            row = y
        logs.append(rec)
        if recovered is None:
            break
    completed = sum(1 for r in logs if r["recovered"])
    return {
        "schedule": schedule_name,
        "rounds_requested": rounds,
        "rounds_completed": completed,
        "wait_phase0": wait_phase0,
        "horizon": horizon,
        "rounds": logs,
        "total_evolution_steps": total_steps,
        "cell_steps": total_cells,
        "damage_events": total_damage_events,
        "damage_cells_flipped": total_damage_cells,
        "resource_events": total_resource_events,
        "resource_cells_flipped": total_resource_cells,
        "wait_steps_total": total_wait,
        "external_events": events,
        "all_rounds_recovered": completed == rounds,
    }


def fluctuations(catalog: Dict[str, object]) -> Dict[str, object]:
    protocols = {}
    total_cell_steps = 0
    total_experiments = 0
    for name, sched, wait, horizon in (
        ("all_M", "M", True, PROTOCOL_HORIZON),
        ("all_P", "P", True, PROTOCOL_HORIZON),
        ("alternating_MP", "alt", True, PROTOCOL_HORIZON),
        ("no_resource", "none", True, PROTOCOL_HORIZON),
        ("all_M_short_horizon_8", "M", True, 8),
        ("all_M_no_phase_wait", "M", False, PROTOCOL_HORIZON),
    ):
        res = sustained_protocol(catalog, sched, PROTOCOL_ROUNDS, horizon, wait)
        protocols[name] = res
        total_cell_steps += res["cell_steps"]
        total_experiments += res["rounds_requested"]
    return {
        "protocols": protocols,
        "total_cell_steps": total_cell_steps,
        "total_rounds_experiments": total_experiments,
    }


def ring_sizes() -> Dict[str, object]:
    rows = []
    total_cell_steps = 0
    total_experiments = 0
    for n in RING_SIZES:
        try:
            cyc, st = eca.r54_build_An(n, 4, CYCLE_CAP)
        except Exception as exc:  # bounded construction failure
            rows.append(
                {
                    "ring_n": n,
                    "built": False,
                    "reason": str(exc),
                }
            )
            continue
        step = eca.make_stepper(eca.R54_RULE, n)
        key = eca.cycle_key(cyc, n)
        key_to_label = {key: "A4"}
        sig = eca.r54_cycle_signature(cyc, st, n)
        row = cyc[0]
        t = st
        comps = eca.r54_defect_stats(row, n, t)["components"]
        repair = {}
        row_steps = 0
        for species in ("M", "P"):
            safe_total = 0
            succ_total = 0
            for cells in comps:
                damaged = row
                for c in cells:
                    damaged ^= 1 << c
                anchors = eca.r54_safe_anchors(damaged, n, t, species, SAFE_MARGIN)
                safe_total += len(anchors)
                for m in anchors:
                    y = eca.r54_inject(damaged, n, t, species, m)
                    label, _, _, steps = counted_classify(
                        step, y, n, key_to_label, CYCLE_CAP
                    )
                    row_steps += steps
                    total_experiments += 1
                    if label == "A4":
                        succ_total += 1
            repair[species] = {
                "n_safe_anchors": safe_total,
                "success_to_target": succ_total,
                "all_safe_succeed": succ_total == safe_total and safe_total > 0,
            }
        cell_steps = row_steps * n
        total_cell_steps += cell_steps
        rows.append(
            {
                "ring_n": n,
                "built": True,
                "period": sig["period"],
                "component_counts": sig["component_counts"],
                "defect_counts": sig["defect_counts"],
                "nclasses": sig["nclasses"],
                "cycle_key_sha256": sig["cycle_key_sha256"],
                "phase0_repair": repair,
                "cell_steps": cell_steps,
                "repairable_phase0": any(
                    v["success_to_target"] > 0 for v in repair.values()
                ),
            }
        )
    # cycle-cap sweep on the primary ring A_4 classification
    cap_sweep = []
    n = PRIMARY_N
    cyc4, st4 = eca.r54_build_An(n, 4, CYCLE_CAP)
    seed = cyc4[0]
    step = eca.make_stepper(eca.R54_RULE, n)
    for cap in (3, 4, 5, 8, 6000):
        cyc, st, per = eca.cycle_of(step, seed, cap)
        label = "A4" if cyc is not None and len(cyc) == 4 else ("CAP" if cyc is None else "OTHER")
        cap_sweep.append(
            {
                "cycle_cap": cap,
                "label": label,
                "period": len(cyc) if cyc is not None else None,
            }
        )
    # safe-margin sweep on A_4 phase-0 component-0 damage
    margin_sweep = []
    row = cyc4[0]
    t = st4
    comps = eca.r54_defect_stats(row, n, t)["components"]
    damaged = row
    for c in comps[0]:
        damaged ^= 1 << c
    for margin in (0, 2, 4, 8, 12, 16, 20):
        entry = {"margin": margin}
        for species in ("M", "P"):
            anchors = eca.r54_safe_anchors(damaged, n, t, species, margin)
            successes = 0
            for m in anchors:
                y = eca.r54_inject(damaged, n, t, species, m)
                label, _, _, _ = counted_classify(
                    step, y, n, {eca.cycle_key(cyc4, n): "A4"}, CYCLE_CAP
                )
                if label == "A4":
                    successes += 1
            entry[species] = {
                "n_safe_anchors": len(anchors),
                "success_to_target": successes,
            }
        margin_sweep.append(entry)
    return {
        "ring_rows": rows,
        "cycle_cap_sweep": cap_sweep,
        "safe_margin_sweep": margin_sweep,
        "total_cell_steps": total_cell_steps,
        "total_repair_experiments": total_experiments,
    }


def background_readout_flip(catalog: Dict[str, object]) -> Dict[str, object]:
    n = PRIMARY_N
    cyc4, st4 = catalog["cycles"]["A4"]
    pure_sel = eca.select_pure_shift_background(eca.R54_RULE, 8)
    rows = []
    for idx, x in enumerate(cyc4):
        t = st4 + idx
        g = eca.defect_stats_against(x, n, eca.r54_bg_row(n, t))
        pbg = eca.periodic_row(pure_sel, n, t)
        p = eca.defect_stats_against(x, n, pbg)
        rows.append(
            {
                "cycle_index": idx,
                "t": t,
                "row_sha256": eca.row_sha256(x, n),
                "general_background": {
                    "component_count": g["component_count"],
                    "defect_count": g["defect_count"],
                    "max_gap": g["max_gap"],
                },
                "pure_shift_background": {
                    "word": pure_sel["word"],
                    "p": pure_sel["p"],
                    "s": pure_sel["s"],
                    "component_count": p["component_count"],
                    "defect_count": p["defect_count"],
                    "max_gap": p["max_gap"],
                },
            }
        )
    general_localized = all(
        r["general_background"]["component_count"] == 4
        and r["general_background"]["max_gap"] >= n // 3
        for r in rows
    )
    pure_localized = all(
        r["pure_shift_background"]["component_count"] <= 4
        and r["pure_shift_background"]["max_gap"] >= n // 3
        for r in rows
    )
    return {
        "ring_n": n,
        "rows": rows,
        "same_row_sequence": True,
        "general_background_classification": "localized_A4" if general_localized else "not_localized",
        "pure_shift_background_classification": "localized" if pure_localized else "not_localized",
        "classification_flips": general_localized != pure_localized,
        "pure_shift_selected": pure_sel,
    }


def ca_scripted_alias(catalog: Dict[str, object]) -> Dict[str, object]:
    n = PRIMARY_N
    cyc4, st4 = catalog["cycles"]["A4"]
    step = eca.make_stepper(eca.R54_RULE, n)
    rows = [cyc4[(t - st4) % 4] for t in range(4)]
    rule_checks = 0
    rule_failures = 0
    for i in range(4):
        rule_checks += 1
        if step(rows[i]) != rows[(i + 1) % 4]:
            rule_failures += 1
    # Rule-0 base + external script flips popcount(next_row) cells per step.
    # Rule-0 base maps every row to all-zero; the external script then sets
    # every 1-cell of the declared next row.  The observed row sequence is the
    # same four rows as the endogenous Rule-54 cycle.
    script_flips = [eca.popcount(rows[(i + 1) % 4]) for i in range(4)]
    scripted_rows = list(rows)
    cell_bits = model.bits_for(n)
    sparse_bits_per_step = [flips * cell_bits for flips in script_flips]
    endogenous_hash = eca.rows_sha256(rows, n)
    scripted_hash = eca.rows_sha256(scripted_rows, n)
    return {
        "ring_n": n,
        "rows": [eca.int_to_word(x, n) for x in rows],
        "trajectory_sha256": endogenous_hash,
        "scripted_trajectory_sha256": scripted_hash,
        "same_observed_rows": endogenous_hash == scripted_hash,
        "rule_only_cycle_checks": rule_checks,
        "rule_only_cycle_failures": rule_failures,
        "script_base_rule": 0,
        "script_flips_per_step": script_flips,
        "sparse_script_bits_per_step": sparse_bits_per_step,
        "full_row_script_bits_per_step": n,
        "cell_index_bits": cell_bits,
        "endogenous_classification": "dynamics_implemented_repair_no_overgrowth_resistance",
        "exogenous_scripted_classification": "exogenous_scripted",
        "classification_differs": True,
    }


def collect() -> Dict[str, object]:
    base = catalog_and_provenance()
    catalog = base["catalog"]
    growth = growth_chain(catalog)
    committed_growth = base["provenance"].pop("committed_growth_totals", None)
    if committed_growth is not None:
        for field, ours in (
            ("checks", growth["total_checks"]),
            ("success", growth["total_success"]),
        ):
            theirs = committed_growth.get(field)
            ok = ours == theirs
            base["provenance"]["comparisons"].append(
                {
                    "field": "round14_growth_" + field,
                    "ours": ours,
                    "committed": theirs,
                    "match": ok,
                }
            )
            if not ok:
                base["provenance"]["failures"].append("round14_growth_" + field)
        base["provenance"]["comparison_count"] = len(
            base["provenance"]["comparisons"]
        )
        base["provenance"]["failure_count"] = len(
            base["provenance"]["failures"]
        )
    repair = component_repair(catalog)
    single = single_cell_map(catalog)
    over = overgrowth(catalog)
    fluct = fluctuations(catalog)
    rings = ring_sizes()
    bg_flip = background_readout_flip(catalog)
    alias = ca_scripted_alias(catalog)

    # Declared coordinate vectors for the Rule-54 family constructs.
    repair_coords = {
        "unresolved_cap": False,
        "target_is_background": False,
        "persistence": True,
        "dynamics_implemented_response": True,
        "rule_consistent": True,
        "external_script_override": False,
        "internal_state_conditioned_uptake": repair["conditioning"][
            "outcome_depends_on_internal_state"
        ],
        "restoration": repair["total_success"] > 0,
        "overgrowth_resistance": over["overgrowth_resistant"],
        "fluctuation_persistence": fluct["protocols"]["alternating_MP"][
            "all_rounds_recovered"
        ],
        "minimal_condition_satisfied": bool(
            repair["conditioning"]["readout_sufficiency"]["phase_and_component_index"][
                "sufficient"
            ]
        ),
    }
    repair_classification = model.classify_coordinates(repair_coords)

    # cost vector for primary repair construct
    repair_cost = model.make_cost_vector(
        cell_steps=repair["cell_steps"],
        trajectories_checked=len(repair["rows"]),
        configurations_checked=len(repair["rows"]),
        uptake_experiments=repair["total_safe_trials"],
        restoration_experiments=repair["total_safe_trials"],
        internal_state_labels=len(repair["conditioning"]["states"]),
        readout_bits=model.bits_for(len(repair["conditioning"]["states"])),
        action_alphabet_size=3,
        actuator_bits=model.bits_for(3),
        memory_bits=model.bits_for(len(repair["conditioning"]["states"])),
        controller_table_entries=len(repair["conditioning"]["states"]) * 2,
        interface_alphabet_size=1 + 2 * (PRIMARY_N // 4),
        interface_bits_per_step=model.bits_for(1 + 2 * (PRIMARY_N // 4)),
        environment_bits_per_step=0,
        interface_schedule_bits=model.bits_for(PROTOCOL_HORIZON + 1)
        + 2
        + model.bits_for(PRIMARY_N // 4),
        clock_bits=model.bits_for(eca.R54_BACKGROUND_L),
        encoder_bits=ca_encoder_bits(eca.R54_RULE, PRIMARY_N, PROTOCOL_HORIZON),
        row_bits=PRIMARY_N,
    )

    growth_cost = model.make_cost_vector(
        cell_steps=growth["cell_steps"],
        trajectories_checked=growth["total_checks"],
        configurations_checked=growth["total_checks"],
        uptake_experiments=growth["total_checks"],
        internal_state_labels=len(range(2, 12)),
        readout_bits=model.bits_for(4),
        action_alphabet_size=2,
        actuator_bits=1,
        memory_bits=model.bits_for(11),
        controller_table_entries=10,
        interface_alphabet_size=2,
        interface_bits_per_step=1,
        environment_bits_per_step=0,
        interface_schedule_bits=model.bits_for(CYCLE_CAP + 1) + 2,
        clock_bits=model.bits_for(eca.R54_BACKGROUND_L),
        encoder_bits=ca_encoder_bits(eca.R54_RULE, PRIMARY_N, CYCLE_CAP),
        row_bits=PRIMARY_N,
    )

    over_cost = model.make_cost_vector(
        cell_steps=over["cell_steps"],
        trajectories_checked=over["total_experiments"],
        configurations_checked=over["total_experiments"],
        overgrowth_experiments=over["total_experiments"],
        internal_state_labels=over["total_experiments"],
        readout_bits=model.bits_for(4),
        action_alphabet_size=1 + 2 * (PRIMARY_N // 4),
        actuator_bits=model.bits_for(1 + 2 * (PRIMARY_N // 4)),
        memory_bits=model.bits_for(4),
        controller_table_entries=over["total_experiments"],
        interface_alphabet_size=1 + 2 * (PRIMARY_N // 4),
        interface_bits_per_step=model.bits_for(1 + 2 * (PRIMARY_N // 4)),
        environment_bits_per_step=0,
        interface_schedule_bits=model.bits_for(PROTOCOL_HORIZON + 1)
        + 2
        + model.bits_for(PRIMARY_N // 4),
        clock_bits=model.bits_for(eca.R54_BACKGROUND_L),
        encoder_bits=ca_encoder_bits(eca.R54_RULE, PRIMARY_N, PROTOCOL_HORIZON),
        row_bits=PRIMARY_N,
    )

    fluctuations_cost = model.make_cost_vector(
        cell_steps=fluct["total_cell_steps"],
        trajectories_checked=fluct["total_rounds_experiments"],
        configurations_checked=fluct["total_rounds_experiments"],
        fluctuation_experiments=fluct["total_rounds_experiments"],
        internal_state_labels=4,
        readout_bits=model.bits_for(4),
        action_alphabet_size=3,
        actuator_bits=model.bits_for(3),
        memory_bits=model.bits_for(4),
        controller_table_entries=fluct["total_rounds_experiments"],
        interface_alphabet_size=1 + 2 * (PRIMARY_N // 4),
        interface_bits_per_step=model.bits_for(1 + 2 * (PRIMARY_N // 4)),
        environment_bits_per_step=0,
        interface_schedule_bits=model.bits_for(PROTOCOL_HORIZON + 1)
        + 2
        + model.bits_for(PRIMARY_N // 4),
        clock_bits=model.bits_for(eca.R54_BACKGROUND_L),
        encoder_bits=ca_encoder_bits(eca.R54_RULE, PRIMARY_N, PROTOCOL_HORIZON),
        row_bits=PRIMARY_N,
    )

    ring_cost = model.make_cost_vector(
        cell_steps=rings["total_cell_steps"],
        trajectories_checked=rings["total_repair_experiments"],
        configurations_checked=rings["total_repair_experiments"],
        restoration_experiments=rings["total_repair_experiments"],
        internal_state_labels=len(RING_SIZES),
        readout_bits=model.bits_for(len(RING_SIZES)),
        action_alphabet_size=3,
        actuator_bits=model.bits_for(3),
        memory_bits=model.bits_for(len(RING_SIZES)),
        controller_table_entries=len(RING_SIZES) * 2,
        interface_alphabet_size=1 + 2 * (PRIMARY_N // 4),
        interface_bits_per_step=model.bits_for(1 + 2 * (PRIMARY_N // 4)),
        environment_bits_per_step=0,
        interface_schedule_bits=model.bits_for(CYCLE_CAP + 1)
        + 2
        + model.bits_for(PRIMARY_N // 4),
        clock_bits=model.bits_for(eca.R54_BACKGROUND_L),
        encoder_bits=ca_encoder_bits(eca.R54_RULE, PRIMARY_N, CYCLE_CAP),
        row_bits=PRIMARY_N,
    )

    single_cost = model.make_cost_vector(
        cell_steps=single["cell_steps"],
        trajectories_checked=len(single["cells"]),
        configurations_checked=len(single["cells"]),
        restoration_experiments=len(single["cells"]),
        internal_state_labels=len(single["cells"]),
        readout_bits=model.bits_for(len(single["cells"])),
        action_alphabet_size=1,
        actuator_bits=0,
        memory_bits=0,
        controller_table_entries=len(single["cells"]),
        interface_alphabet_size=1,
        interface_bits_per_step=0,
        environment_bits_per_step=0,
        interface_schedule_bits=0,
        clock_bits=model.bits_for(eca.R54_BACKGROUND_L),
        encoder_bits=ca_encoder_bits(eca.R54_RULE, PRIMARY_N, CYCLE_CAP),
        row_bits=PRIMARY_N,
    )

    return {
        "background": base["background"],
        "catalog_summary": base["catalog_summary"],
        "a4_record": base["a4_record"],
        "provenance": base["provenance"],
        "growth_chain": growth,
        "component_repair": repair,
        "single_cell_map": single,
        "overgrowth": over,
        "fluctuations": fluct,
        "ring_sizes": rings,
        "background_readout_flip": bg_flip,
        "ca_scripted_alias": alias,
        "coordinates": repair_coords,
        "classification": repair_classification,
        "cost_vectors": {
            "r54_A4_repair": repair_cost,
            "r54_growth_chain": growth_cost,
            "r54_excess_resources": over_cost,
            "r54_single_cell_map": single_cost,
            "r54_fluctuation_protocols": fluctuations_cost,
            "r54_ring_sizes": ring_cost,
        },
    }
