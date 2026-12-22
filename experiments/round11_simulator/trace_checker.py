"""Exact trace checker: simulator prediction vs independent direct CA.

Observables checked:

* **full row** (strongest): at every integer time ``t`` outside a collision
  settling window, the simulator's predicted defect (XOR of predicted particle
  templates at their lab anchors) is compared bit-for-bit with the direct CA
  defect row ``X_t XOR B_t`` on the same ring.  The implied full row equality
  is exact.
* **particle list** (up to declared ordering/phase): at declared sample times,
  the predicted particle list sorted by lab anchor is checked; the XOR of its
  templates must equal the actual defect, every predicted particle template
  must be present with its declared phase, and all templates must have
  disjoint supports (so the list is an exact decomposition of the defect).

Cost accounting is exact integer counting: direct simulation cost is
``N * T`` cell-rule evaluations; event-driven cost is the simulator's counted
particle-level operations (state advances, pair schedules, reaction lookups,
events, segments), independent of ``T``.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence

from . import core
from . import direct_ca
from .catalog import Dataset
from .simulator import Particle, SimulationResult


def _predicted_lab_particles(
    dataset: Dataset, result: SimulationResult, t: int
) -> List[Dict[str, object]]:
    particles = result.state_at(t, dataset)
    out = []
    for p in particles:
        lab_anchor = dataset.background.lab_anchor(p.frame_pos, t) % result.n
        out.append(
            {
                "species_id": p.species_id,
                "phase": int(p.phase),
                "lab_anchor": int(lab_anchor),
                "frame_pos": int(p.frame_pos % result.n),
            }
        )
    out.sort(key=lambda row: (row["lab_anchor"], row["species_id"], row["phase"]))
    return out


def _defect_and_overlap(
    dataset: Dataset, n: int, rows: Sequence[Dict[str, object]]
) -> tuple[int, int]:
    defect = 0
    covered = 0
    overlap = 0
    for row in rows:
        sp = dataset.species[str(row["species_id"])]
        mask = core.template_mask(
            sp.shapes, int(row["phase"]), int(row["lab_anchor"]), n
        )
        overlap |= covered & mask
        covered |= mask
        defect ^= mask
    return defect, overlap


def check_trace(
    dataset: Dataset,
    result: SimulationResult,
    initial_particles: Sequence[Dict[str, object]],
    sample_times: Optional[Sequence[int]] = None,
    tag: str = "trace",
) -> Dict[str, object]:
    """Decide exact agreement between ``result`` and direct CA evolution."""
    n = result.n
    T = result.horizon
    direct = direct_ca.evolve_direct(dataset, n, T, initial_particles, tag=tag)
    checked_times = 0
    skipped_window_times = 0
    mismatches: List[Dict[str, object]] = []
    for t in range(T + 1):
        if result.is_in_window(t):
            skipped_window_times += 1
            continue
        pred_rows = _predicted_lab_particles(dataset, result, t)
        pred_defect, pred_overlap = _defect_and_overlap(dataset, n, pred_rows)
        actual_defect = direct["defects"][t]
        checked_times += 1
        if pred_defect != actual_defect or pred_overlap != 0:
            mismatches.append(
                {
                    "t": t,
                    "pred_defect_popcount": pred_defect.bit_count(),
                    "actual_defect_popcount": actual_defect.bit_count(),
                    "overlap": pred_overlap.bit_count(),
                }
            )
    if sample_times is None:
        # Declared sample times: all free segment endpoints plus one time after
        # each reaction window.
        sample_set = set()
        for seg in result.segments:
            sample_set.add(seg.t_start)
            sample_set.add(seg.t_end)
        for _, react in result.windows:
            if react <= T:
                sample_set.add(react)
        sample_times = sorted(t for t in sample_set if 0 <= t <= T and not result.is_in_window(t))
    sample_checks: List[Dict[str, object]] = []
    for t in sample_times:
        if result.is_in_window(t):
            sample_checks.append({"t": t, "status": "skipped_window"})
            continue
        pred_rows = _predicted_lab_particles(dataset, result, t)
        pred_defect, overlap = _defect_and_overlap(dataset, n, pred_rows)
        actual_defect = direct["defects"][t]
        pred_lab_row = direct["background_rows"][t] ^ pred_defect
        actual_lab_row = direct["rows"][t]
        window_bits_checked = 0
        window_rows_match = True
        for r in pred_rows:
            sp = dataset.species[str(r["species_id"])]
            phase = int(r["phase"])
            anchor = int(r["lab_anchor"])
            for off in range(max(sp.shapes[phase]) + 1):
                idx = (anchor + off) % n
                window_bits_checked += 1
                if ((actual_lab_row >> idx) & 1) != ((pred_lab_row >> idx) & 1):
                    window_rows_match = False
        sample_checks.append(
            {
                "t": int(t),
                "particle_count": len(pred_rows),
                "particle_list": [
                    {
                        "species_id": r["species_id"],
                        "phase": int(r["phase"]),
                        "lab_anchor_mod_N": int(r["lab_anchor"]),
                    }
                    for r in pred_rows
                ],
                "defect_matches_xor_of_templates": pred_defect == actual_defect,
                "templates_pairwise_disjoint": overlap == 0,
                "actual_defect_cells": int(actual_defect.bit_count()),
                "predicted_defect_cells": int(pred_defect.bit_count()),
                "window_rows_bits_checked": int(window_bits_checked),
                "window_rows_match": bool(window_rows_match),
            }
        )
    event_log_sha256 = core.sha256_text(_canonical_events(result))
    direct_cost = {
        "cells": n,
        "steps": T,
        "rows": T + 1,
        "cell_updates": n * T,
        "rule_evaluations": n * T,
    }
    event_ops = (
        result.cost["state_advances"]
        + result.cost["pair_schedules"]
        + result.cost["reaction_lookups"]
        + result.cost["events"]
        + result.cost["segments"]
    )
    cost_accounting = {
        "direct": direct_cost,
        "event_driven": dict(result.cost),
        "event_operation_count": int(event_ops),
        "direct_cell_updates_per_event_op": (
            None if event_ops == 0 else f"{n * T}/{event_ops}"
        ),
        "cost_coordinates_separate": (
            "direct=N*T cell-rule evaluations; event_driven=counted particle-level "
            "state advances/pair schedules/reaction lookups/events/segments"
        ),
    }
    return {
        "dataset": dataset.key,
        "rule": dataset.rule,
        "N": n,
        "horizon": T,
        "checked_free_times": checked_times,
        "skipped_window_times": skipped_window_times,
        "collision_windows": [list(w) for w in result.windows],
        "mismatch_count": len(mismatches),
        "mismatches": mismatches[:10],
        "first_mismatch": mismatches[0] if mismatches else None,
        "exact_full_row_agreement": len(mismatches) == 0,
        "sample_checks": sample_checks,
        "sample_checks_all_pass": all(
            c.get("status") == "skipped_window"
            or (
                c.get("defect_matches_xor_of_templates")
                and c.get("templates_pairwise_disjoint")
                and c.get("window_rows_match")
            )
            for c in sample_checks
        ),
        "window_rows_all_match": all(
            c.get("status") == "skipped_window" or c.get("window_rows_match")
            for c in sample_checks
        ),
        "hashes": {
            "direct_rows_sha256": [direct["row_sha256"][0], direct["row_sha256"][-1]],
            "direct_spacetime_sha256": direct["spacetime_sha256"],
            "direct_defect_spacetime_sha256": direct["defect_spacetime_sha256"],
            "simulator_event_log_sha256": event_log_sha256,
        },
        "cost_accounting": cost_accounting,
        "events": result.events,
    }


def _canonical_events(result: SimulationResult) -> str:
    import json

    return json.dumps(result.events, sort_keys=True, separators=(",", ":"))
