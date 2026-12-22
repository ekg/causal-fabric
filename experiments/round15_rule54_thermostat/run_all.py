"""Deterministic driver for Round-15 lane ``rule54-thermostat``.

Starting from the Round-14 Rule-54 general temporal-cycle resource-recruiting
oscillator family (A_2..A_12, M/P, background 1000/1101/0010/0111), this lane
implements its own exact core and tests four operational properties over
declared finite rings, caps and frames:

1. internal-state-conditioned uptake/refusal tables,
2. autonomous damaged-structure restoration,
3. overgrowth behaviour under excess resources,
4. persistence under sustained deterministic environmental schedules,

plus constructive extended-token searches with bounded positive witnesses and
explicit obstructions, baseline/negative controls, and SHA-256 provenance of the
prior committed Round-14 data (parsed as data only; no sibling-lane imports).

Writes ``data/results.json`` and ``manifest.json`` in this lane directory.
Exact integer/Boolean arithmetic and SHA-256 only; no floating point, no RNG.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import core

LANE = "round15_rule54_thermostat"
OWNER = "round15-rule54-thermostat"
ROUND = 15
COMMAND = "python3 -m experiments.round15_rule54_thermostat.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round15_rule54_thermostat.py"
LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

SOURCE_FILES = [
    "experiments/round15_rule54_thermostat/__init__.py",
    "experiments/round15_rule54_thermostat/core.py",
    "experiments/round15_rule54_thermostat/run_all.py",
    "experiments/round15_rule54_thermostat/notes.md",
    "experiments/round15_rule54_thermostat/claims.tsv",
    "tests/test_round15_rule54_thermostat.py",
]

PRIOR_ROUND14 = "experiments/round14_competitive_hunt/data/results.json"

CAPS: Dict[str, Any] = {
    "rule": core.RULE,
    "background_words": list(core.BACKGROUND_WORDS),
    "background_spatial_period": core.BACKGROUND_P,
    "background_temporal_period": core.BACKGROUND_L,
    "primary_ring_n": 80,
    "scaling_rings": [120, 160, 320],
    "catalog_order_max": 12,
    "extended_domain_order_max": 38,
    "wrap_domain_orders": [39, 40],
    "cycle_detection_cap": core.DEFAULT_CYCLE_CAP,
    "safe_anchor_margin": core.SAFE_MARGIN,
    "resource_species": ["M", "P"],
    "uptake_orders": list(range(2, 12)),
    "uptake_phases": [0, 1, 2, 3],
    "all_anchor_orders": [2, 3, 4, 5, 6],
    "all_anchor_phases": [0, 1, 2, 3],
    "all_anchors_per_order": 20,
    "local_token_orders": [4, 6],
    "local_token_phases": [0, 2],
    "local_token_lengths": [1, 2, 3],
    "component_deletion_orders": list(range(2, 13)),
    "component_deletion_phases": [0, 1, 2, 3],
    "recovery_horizon": 300,
    "single_cell_orders": [4, 6],
    "single_cell_phases": [0, 1, 2, 3],
    "region_orders": [4, 6],
    "region_phases": [0, 2],
    "region_lengths": [1, 2, 3, 4, 5, 6, 7, 8],
    "region_starts": "all 0..N-1",
    "multi_component_orders": [4, 5, 6, 8],
    "multi_component_phases": [0, 2],
    "token_gating_orders": [5, 6],
    "token_gating_phases": [0, 2],
    "token_gating_pairs": "all C(N,2)=3160 pairs",
    "contiguous_token_lengths": [1, 2, 3, 4],
    "localized_window": 6,
    "localized_window_sizes": [2, 3],
    "setpoint_targets": [4, 5, 6],
    "token_horizon": 120,
    "simultaneous_prefix_order": 4,
    "repeated_supply_max_rounds": 40,
    "repeated_supply_sequences": [["M"], ["P"], ["M", "P"]],
    "excess_all_anchor_orders": [4, 6, 8, 30, 32, 33, 38],
    "excess_classification_cap": 2000,
    "sustained_rounds": 4,
    "sustained_horizon": 320,
    "fluctuation_horizon": 600,
    "control_ring_widths": [1, 2, 3, 4, 5, 6],
    "rule30_line_width": 160,
    "rule30_seed_cell": 60,
    "rule30_horizon": 30,
    "rule90_line_width": 90,
    "rule90_seed_cell": 45,
    "rule90_horizon": 32,
}


def _sha256_file(path: Path) -> Tuple[str, int]:
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest(), len(data)


def _cycle_result(
    step,
    y: int,
    n: int,
    framed_map,
    orbit_map,
    cache: Optional[Dict[int, int]] = None,
    cap: int = core.DEFAULT_CYCLE_CAP,
    t_abs: int = 0,
) -> Dict[str, Any]:
    """Exact cycle classification from state ``y`` at absolute time ``t_abs``.

    The reported declared-frame signature is evaluated at the absolute time the
    cycle is entered (``t_abs + transient_steps``).
    """
    cycle, start, period = core.cycle_of(step, y, cap)
    if cycle is None:
        return {"label": "CAP", "cycle": None, "start": None, "period": None,
                "transient_steps": None}
    info = core.classify_cycle_framed(
        cycle, t_abs + start, n, framed_map, orbit_map, cache
    )
    info["cycle"] = cycle
    info["transient_steps"] = start
    return info


def _target_status(
    step,
    y: int,
    t_abs: int,
    n: int,
    raw_orbit: set,
    target_label: str,
    framed_map,
    orbit_map,
    H: int,
    cache: Optional[Dict[int, int]] = None,
) -> Dict[str, Any]:
    """Fast raw-orbit hit screen plus exact declared-frame label at cycle entry.

    Reports ``raw_orbit_hit`` (hit within H into any rotation of the target raw
    orbit) and ``framed_aligned`` (the cycle entered at the hit has exact
    component-count readout equal to ``target_label``).
    """
    x = y
    dt = None
    for k in range(H + 1):
        if x in raw_orbit:
            dt = k
            break
        x = step(x)
    if dt is None:
        return {
            "raw_orbit_hit": False,
            "hit_steps": None,
            "framed_aligned": False,
            "label": None,
        }
    info = _cycle_result(
        step, y, n, framed_map, orbit_map, cache, cap=H + 8, t_abs=t_abs
    )
    info["raw_orbit_hit"] = True
    info["hit_steps"] = dt
    info["target_label"] = target_label
    info["framed_aligned"] = bool(info.get("label") == target_label)
    return info


def _cycle_label_keymap(step, y, n, key_to_name, cache=None, cap=core.DEFAULT_CYCLE_CAP):
    cy, st, per = core.cycle_of(step, y, cap)
    if cy is None:
        return {"label": "CAP", "cycle_key": None}
    key = core.cycle_key(cy, n, cache)
    lab = core.label_for_key(key, key_to_name)
    return {"label": lab if lab is not None else "OTHER", "cycle_key": key}


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------

def _stepper_verification() -> Dict[str, Any]:
    checks = 0
    failures = []
    for rule in (54, 110, 184, 30, 90, 0, 255):
        for width in (1, 2, 3, 4, 5):
            fast = core.make_stepper(rule, width)
            for x in range(1 << width):
                checks += 1
                if fast(x) != core.step_naive(rule, x, width):
                    failures.append([rule, width, x])
    return {"checks": checks, "failures": failures}


def _provenance_section() -> Dict[str, Any]:
    path = ROOT / PRIOR_ROUND14
    sha, size = _sha256_file(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    orders = {
        str(int(o["order"])): {
            "start_t": o["start_t"],
            "period": o["period"],
            "nclasses": o["nclasses"],
            "component_counts": o["component_counts"],
            "defect_counts": o["defect_counts"],
            "cycle_rows_sha256": o["cycle_rows_sha256"],
            "cycle_key_sha256": o["cycle_key_sha256"],
        }
        for o in data["organization_catalog"]["orders"]
    }
    extracted = {
        "catalog_orders": orders,
        "named_class_count": data["organization_catalog"]["named_class_count"],
        "resource_uptake_growth": {
            "checks": data["resource_uptake_growth"]["totals"]["checks"],
            "success": data["resource_uptake_growth"]["totals"]["success"],
            "failures": len(data["resource_uptake_growth"]["totals"]["failures"]),
        },
        "organization_witness_A4": {
            k: data["organization_witness_A4"][k]
            for k in (
                "period",
                "component_counts",
                "defect_counts",
                "cycle_rows_sha256",
                "cycle_key_sha256",
                "cycle_start_t",
            )
        },
        "background": {
            k: data["background"][k]
            for k in (
                "background_words",
                "spatial_period_p",
                "temporal_period_L",
                "pure_shift_s",
                "pure_shift_applicable",
                "signed_s",
                "F_of_1000",
            )
        },
    }
    return {
        "prior_file": PRIOR_ROUND14,
        "sha256": sha,
        "bytes": size,
        "parsed_as": "read-only data; no code imported",
        "extracted": extracted,
    }


def _baseline_reproduction(n: int, provenance: Dict[str, Any], cache) -> Dict[str, Any]:
    step = core.make_stepper(core.RULE, n)
    key_to_name, cycles = core.build_round14_catalog(n, 12)
    prior_orders = provenance["extracted"]["catalog_orders"]
    records = []
    reproduced = 0
    for order in range(2, 13):
        cy, st = cycles[order]
        rows_sha = core.rows_sha256(cy, n)
        key_sha = core.cycle_key_sha256(core.cycle_key(cy, n, cache), n)
        sig = core.raw_cycle_signature(cy, st, n)
        prior = prior_orders[str(order)]
        match = {
            "rows_sha256": rows_sha == prior["cycle_rows_sha256"],
            "key_sha256": key_sha == prior["cycle_key_sha256"],
            "start_t": st == prior["start_t"],
            "period": len(cy) == prior["period"],
            "component_counts": sig["component_counts"] == prior["component_counts"],
            "defect_counts": sig["defect_counts"] == prior["defect_counts"],
        }
        if all(match.values()):
            reproduced += 1
        records.append(
            {
                "order": order,
                "start_t": st,
                "period": len(cy),
                "component_counts": sig["component_counts"],
                "defect_counts": sig["defect_counts"],
                "cycle_rows_sha256": rows_sha,
                "cycle_key_sha256": key_sha,
                "matches_prior": match,
            }
        )
    # Resource identities and injection formula.
    checks = 0
    failures = []
    for species in ("M", "P"):
        ref_cycle, ref_start = cycles[species]
        for t in range(4):
            expected = sorted(core.inject_cells(n, t, species, 0))
            got = sorted(core.defect_cells(ref_cycle[t % len(ref_cycle)], n, ref_start + t))
            checks += 1
            if got != expected:
                failures.append([species, "reference_trajectory", t, got, expected])
        bg0 = core.bg_row(n, 0)
        for m in range(n // 4):
            y = core.inject(bg0, n, 0, species, m)
            res = _cycle_label_keymap(step, y, n, key_to_name, cache)
            checks += 1
            if res["label"] != species:
                failures.append([species, "anchor", m, res["label"]])
    resource_verification = {"checks": checks, "failures": failures}
    # Growth 255/255 independent reproduction.
    growth_checks = 0
    growth_success = 0
    growth_failures = []
    growth_rows = []
    for order in range(2, 12):
        cy, st = cycles[order]
        x = cy[0]
        t = st
        target_key = core.cycle_key(cycles[order + 1][0], n, cache)
        per_species = {}
        for sp in ("M", "P"):
            anchors = core.safe_anchors(x, n, t, sp, core.SAFE_MARGIN)
            succ = 0
            for m in anchors:
                y = core.inject(x, n, t, sp, m)
                res = _cycle_label_keymap(step, y, n, key_to_name, cache)
                growth_checks += 1
                if res["cycle_key"] == target_key:
                    succ += 1
                    growth_success += 1
                else:
                    growth_failures.append([order, sp, m, res["label"]])
            per_species[sp] = {
                "n_safe_anchors": len(anchors),
                "success_to_next_class": succ,
            }
        growth_rows.append({"order": order, "next_order": order + 1, "species": per_species})
    return {
        "ring_n": n,
        "catalog_records": records,
        "catalog_orders_reproduced": reproduced,
        "catalog_orders_expected": 11,
        "named_class_count": len(key_to_name),
        "resource_injection_verification": resource_verification,
        "growth_reproduction": {
            "checks": growth_checks,
            "success": growth_success,
            "failures": growth_failures,
            "rows": growth_rows,
        },
        "prior_growth": provenance["extracted"]["resource_uptake_growth"],
        "A4_witness": {
            "cycle_rows_sha256": core.rows_sha256(cycles[4][0], n),
            "cycle_key_sha256": core.cycle_key_sha256(
                core.cycle_key(cycles[4][0], n, cache), n
            ),
            "component_counts": core.raw_cycle_signature(cycles[4][0], cycles[4][1], n)[
                "component_counts"
            ],
            "defect_counts": core.raw_cycle_signature(cycles[4][0], cycles[4][1], n)[
                "defect_counts"
            ],
        },
    }


def _catalog_extension(n: int, rings: Sequence[int], cache) -> Dict[str, Any]:
    step = core.make_stepper(core.RULE, n)
    framed_map, orbit_map, cycles = core.build_extended_catalog(n, 38)
    alias_pairs = sorted(
        tuple(sorted(v)) for v in orbit_map.values()
        if len(v) > 1 and all(x.startswith("A") for x in v)
    )
    records = []
    anomalies = []
    for order in range(2, 39):
        cy, st = cycles[order]
        sig = core.raw_cycle_signature(cy, st, n)
        aligned = (
            len(cy) == 4
            and sig["component_counts"] == [order] * 4
            and sig["nclasses"] == 4
        )
        if not aligned:
            anomalies.append(
                {
                    "order": order,
                    "period": len(cy),
                    "component_counts": sig["component_counts"],
                    "defect_counts": sig["defect_counts"],
                }
            )
        records.append(
            {
                "order": order,
                "start_t": st,
                "period": len(cy),
                "nclasses": sig["nclasses"],
                "component_counts": sig["component_counts"],
                "defect_counts": sig["defect_counts"],
                "aligned": bool(aligned),
                "rows_sha256": core.rows_sha256(cy, n),
                "key_sha256": core.cycle_key_sha256(core.cycle_key(cy, n, cache), n),
            }
        )
    wraps = []
    for order in (39, 40):
        cy, st, per = core.build_An_domain(n, order)
        sig = core.raw_cycle_signature(cy, st, n)
        min_sig = core.min_frame_signature(cy, st, n)
        wraps.append(
            {
                "domain_order": order,
                "start_t": st,
                "period": per,
                "component_counts": sig["component_counts"],
                "defect_counts": sig["defect_counts"],
                "key_sha256": core.cycle_key_sha256(core.cycle_key(cy, n, cache), n),
                "rows_sha256": core.rows_sha256(cy, n),
                "min_frame_component_counts": min_sig["component_counts"],
                "min_frame_delta": min_sig["temporal_delta"],
                "min_frame_shift": min_sig["background_shift"],
            }
        )
    # Safe-anchor capacity curve on N=80 (aligned domain representatives).
    capacity = []
    for order in range(2, 39):
        cy, st = cycles[order]
        x = cy[0]
        t = st
        m_anchors = core.safe_anchors(x, n, t, "M", core.SAFE_MARGIN)
        p_anchors = core.safe_anchors(x, n, t, "P", core.SAFE_MARGIN)
        capacity.append(
            {
                "order": order,
                "n_safe_M": len(m_anchors),
                "n_safe_P": len(p_anchors),
                "first_safe_M": m_anchors[0] if m_anchors else None,
                "first_safe_P": p_anchors[0] if p_anchors else None,
            }
        )
    max_safe_M = max(c["order"] for c in capacity if c["n_safe_M"] > 0)
    max_safe_P = max(c["order"] for c in capacity if c["n_safe_P"] > 0)
    # Bounded scaling-ring checks.
    scaling = []
    for n2 in rings:
        step2 = core.make_stepper(core.RULE, n2)
        framed_map2, orbit_map2, _cycles2 = core.build_extended_catalog(n2, 6)
        ring_rec = {"ring_n": n2}
        for order in (4, 6):
            cy, st, per = core.build_An_domain(n2, order)
            sig = core.raw_cycle_signature(cy, st, n2)
            anchors = core.safe_anchors(cy[0], n2, st, "M", core.SAFE_MARGIN)
            ring_rec["A%d" % order] = {
                "period": per,
                "component_counts": sig["component_counts"],
                "defect_counts": sig["defect_counts"],
                "n_safe_M": len(anchors),
                "rows_sha256": core.rows_sha256(cy, n2),
                "key_sha256": core.cycle_key_sha256(core.cycle_key(cy, n2, cache), n2),
            }
        # growth A4 + first safe M -> framed A5
        cy4, st4, _ = core.build_An_domain(n2, 4)
        cy5, st5, _ = core.build_An_domain(n2, 5)
        anchors = core.safe_anchors(cy4[0], n2, st4, "M", core.SAFE_MARGIN)
        if anchors:
            y = core.inject(cy4[0], n2, st4, "M", anchors[0])
            ring_rec["growth_A4_first_safe_M"] = _target_status(
                step2,
                y,
                st4,
                n2,
                core.orbit_all_rotations(cy5, n2),
                "A5",
                framed_map2,
                orbit_map2,
                core.DEFAULT_CYCLE_CAP,
                cache,
            )
        else:
            ring_rec["growth_A4_first_safe_M"] = None
        scaling.append(ring_rec)
    return {
        "ring_n": n,
        "orders_2_to_38": records,
        "anomalies": anomalies,
        "raw_orbit_alias_pairs": [list(p) for p in alias_pairs],
        "wrap_orders": wraps,
        "safe_anchor_capacity": capacity,
        "max_order_with_safe_M": max_safe_M,
        "max_order_with_safe_P": max_safe_P,
        "scaling_rings": scaling,
    }


def _uptake_safe_by_phase(n: int, cache) -> Dict[str, Any]:
    step = core.make_stepper(core.RULE, n)
    framed_map, orbit_map, cycles = core.build_extended_catalog(n, 38)
    rows = []
    total_trials = 0
    total_raw_target = 0
    total_aligned_readout = 0
    misaligned_witnesses = []
    for order in CAPS["uptake_orders"]:
        cy, st = cycles[order]
        target_key = core.cycle_key(cycles[order + 1][0], n, cache)
        target_sig = core.raw_cycle_signature(*cycles[order + 1], n)
        for phase in CAPS["uptake_phases"]:
            x = cy[phase]
            t = st + phase
            per_species = {}
            for sp in ("M", "P"):
                anchors = core.safe_anchors(x, n, t, sp, core.SAFE_MARGIN)
                raw_target = 0
                aligned_readout = 0
                sig_counter: Counter = Counter()
                for m in anchors:
                    y = core.inject(x, n, t, sp, m)
                    res = _cycle_result(
                        step, y, n, framed_map, orbit_map, cache, t_abs=t
                    )
                    total_trials += 1
                    if res["cycle_key"] == target_key:
                        raw_target += 1
                        total_raw_target += 1
                    cc = tuple(res["raw_signature"]["component_counts"])
                    dc = tuple(res["raw_signature"]["defect_counts"])
                    sig_counter[(cc, dc)] += 1
                    if res.get("framed_aligned"):
                        aligned_readout += 1
                        total_aligned_readout += 1
                    elif len(misaligned_witnesses) < 12:
                        misaligned_witnesses.append(
                            {
                                "order": order,
                                "phase": phase,
                                "species": sp,
                                "anchor": m,
                                "raw_label": res["label"],
                                "raw_component_counts": list(cc),
                                "raw_defect_counts": list(dc),
                            }
                        )
                per_species[sp] = {
                    "n_safe_anchors": len(anchors),
                    "anchors": anchors,
                    "raw_class_target": raw_target,
                    "aligned_readout_target": aligned_readout,
                    "raw_signature_counts": [
                        {"component_counts": list(k[0]), "defect_counts": list(k[1]), "count": v}
                        for k, v in sorted(sig_counter.items())
                    ],
                }
            rows.append({"order": order, "phase": phase, "species": per_species})
    return {
        "rows": rows,
        "totals": {
            "trials": total_trials,
            "raw_class_target": total_raw_target,
            "aligned_readout_target": total_aligned_readout,
            "misaligned_readout_trials": total_trials - total_aligned_readout,
        },
        "misaligned_readout_witnesses": misaligned_witnesses,
        "note": (
            "raw_class_target means the exact raw cycle_key equals the A_{n+1} "
            "catalog key (translation/time-reindex gauge). aligned_readout_target "
            "additionally requires the declared-frame (0,0) defect component "
            "counts to equal n+1 at every cycle phase; frame-shifted raw orbits "
            "may have different declared-frame readouts."
        ),
    }


def _uptake_all_anchors(n: int, cache) -> Dict[str, Any]:
    step = core.make_stepper(core.RULE, n)
    framed_map, orbit_map, cycles = core.build_extended_catalog(n, 38)
    tables = []
    state_dependence_count = 0
    witnesses = []
    for order in CAPS["all_anchor_orders"]:
        cy, st = cycles[order]
        target_label = "A%d" % (order + 1)
        # per phase/species anchor -> outcome label
        outcome_map: Dict[Tuple[int, str], List[str]] = {}
        for phase in CAPS["all_anchor_phases"]:
            x = cy[phase]
            t = st + phase
            for sp in ("M", "P"):
                safe_set = set(core.safe_anchors(x, n, t, sp, core.SAFE_MARGIN))
                labels = []
                safe_outcomes: Counter = Counter()
                unsafe_outcomes: Counter = Counter()
                for m in range(n // 4):
                    y = core.inject(x, n, t, sp, m)
                    res = _cycle_result(
                        step, y, n, framed_map, orbit_map, cache, t_abs=t
                    )
                    lab = res["label"]
                    labels.append(lab)
                    if m in safe_set:
                        safe_outcomes[lab] += 1
                    else:
                        unsafe_outcomes[lab] += 1
                outcome_map[(phase, sp)] = labels
                tables.append(
                    {
                        "order": order,
                        "phase": phase,
                        "species": sp,
                        "n_anchors": n // 4,
                        "n_safe": len(safe_set),
                        "safe_outcomes": dict(sorted(safe_outcomes.items())),
                        "unsafe_outcomes": dict(sorted(unsafe_outcomes.items())),
                    }
                )
        # state-dependent anchors: outcome differs across phases or species
        for sp in ("M", "P"):
            for m in range(n // 4):
                by_phase = {ph: outcome_map[(ph, sp)][m] for ph in CAPS["all_anchor_phases"]}
                if len(set(by_phase.values())) > 1:
                    state_dependence_count += 1
                    if len(witnesses) < 15:
                        witnesses.append(
                            {
                                "order": order,
                                "species": sp,
                                "anchor": m,
                                "outcome_by_phase": {str(k): v for k, v in by_phase.items()},
                            }
                        )
        # across order for fixed phase/species/anchor
        if order == 2:
            order_maps = {}
        order_maps[order] = outcome_map
    # order dependence at same phase/species/anchor (orders 2..6)
    order_dependence_count = 0
    order_witnesses = []
    for ph in CAPS["all_anchor_phases"]:
        for sp in ("M", "P"):
            for m in range(n // 4):
                vals = {o: order_maps[o][(ph, sp)][m] for o in CAPS["all_anchor_orders"]}
                if len(set(vals.values())) > 1:
                    order_dependence_count += 1
                    if len(order_witnesses) < 10:
                        order_witnesses.append(
                            {
                                "phase": ph,
                                "species": sp,
                                "anchor": m,
                                "outcome_by_order": {str(k): v for k, v in vals.items()},
                            }
                        )
    return {
        "tables": tables,
        "state_dependent_anchor_count": state_dependence_count,
        "state_dependence_witnesses": witnesses,
        "order_dependent_anchor_count": order_dependence_count,
        "order_dependence_witnesses": order_witnesses,
        "note": (
            "all N/4 anchors (safe and unsafe) are scanned per order/phase/species; "
            "safe anchors are reported separately from unsafe anchors."
        ),
    }


def _local_token_uptake(n: int, cache) -> Dict[str, Any]:
    step = core.make_stepper(core.RULE, n)
    framed_map, orbit_map, cycles = core.build_extended_catalog(n, 38)
    rows = []
    for order in CAPS["local_token_orders"]:
        cy, st = cycles[order]
        target_label = "A%d" % order
        for phase in CAPS["local_token_phases"]:
            x = cy[phase]
            for length in CAPS["local_token_lengths"]:
                counts: Counter = Counter()
                bg_counts: Counter = Counter()
                for start in range(n):
                    T = core.token_contiguous(n, start, length)
                    res = _cycle_result(
                        step, x ^ T, n, framed_map, orbit_map, cache, t_abs=phase
                    )
                    counts[res["label"]] += 1
                    res_bg = _cycle_result(
                        step,
                        core.bg_row(n, 0) ^ T,
                        n,
                        framed_map,
                        orbit_map,
                        cache,
                        t_abs=0,
                    )
                    bg_counts[res_bg["label"]] += 1
                rows.append(
                    {
                        "order": order,
                        "phase": phase,
                        "token_length": length,
                        "on_oscillator_outcomes": dict(sorted(counts.items())),
                        "on_background_outcomes": dict(sorted(bg_counts.items())),
                        "refused_count": counts.get(target_label, 0),
                    }
                )
    return {
        "rows": rows,
        "note": (
            "contiguous cell-flip tokens of lengths 1..3 at all starts, injected "
            "into intact A_order (and into pure background as a negative control)"
        ),
    }


def _conditional_gating(n: int, cache) -> Dict[str, Any]:
    step = core.make_stepper(core.RULE, n)
    framed_map, orbit_map, cycles = core.build_extended_catalog(n, 38)
    H = CAPS["token_horizon"]

    def status(y, t_abs, cy, label):
        return _target_status(
            step,
            y,
            t_abs,
            n,
            core.orbit_all_rotations(cy, n),
            label,
            framed_map,
            orbit_map,
            H,
            cache,
        )

    pair_results = []
    framed_witnesses = []
    raw_only_witnesses = []
    gauge_witnesses = []
    localized_obstruction = []
    for order in CAPS["token_gating_orders"]:
        cy, st = cycles[order]
        label = "A%d" % order
        raw_orbit = core.orbit_all_rotations(cy, n)
        for phase in CAPS["token_gating_phases"]:
            x = cy[phase]
            t = st + phase
            comps = core.defect_components(x, n, t)
            comp_states = []
            for ci, comp in enumerate(comps):
                xd = core.remove_components(x, comps, [ci])
                st_alone = _target_status(
                    step, xd, t, n, raw_orbit, label, framed_map, orbit_map, H, cache
                )
                comp_states.append(
                    {
                        "ci": ci,
                        "comp": tuple(comp),
                        "xd": xd,
                        "alone_raw": st_alone["raw_orbit_hit"],
                        "alone_framed": st_alone["framed_aligned"],
                        "alone_label": st_alone["label"],
                    }
                )
            dmg_raw = [c for c in comp_states if not c["alone_raw"]]
            dmg_framed = [c for c in comp_states if not c["alone_framed"]]
            pair_framed = []
            pair_raw_only = []
            pairs_scanned = 0
            for i in range(n):
                for j in range(i + 1, n):
                    pairs_scanned += 1
                    T = core.token_pair(n, i, j)
                    st_intact = _target_status(
                        step, x ^ T, t, n, raw_orbit, label, framed_map, orbit_map, H, cache
                    )
                    if not st_intact["raw_orbit_hit"]:
                        continue
                    for c in comp_states:
                        if c["alone_raw"] and c["alone_framed"]:
                            continue
                        st_dmg = _target_status(
                            step,
                            c["xd"] ^ T,
                            t,
                            n,
                            raw_orbit,
                            label,
                            framed_map,
                            orbit_map,
                            H,
                            cache,
                        )
                        raw_gated = st_dmg["raw_orbit_hit"] and not c["alone_raw"]
                        framed_gated = (
                            st_intact["framed_aligned"]
                            and st_dmg["framed_aligned"]
                            and not c["alone_framed"]
                        )
                        if not (raw_gated or framed_gated):
                            continue
                        rec = {
                            "order": order,
                            "phase": phase,
                            "component_index": c["ci"],
                            "component_cells": list(c["comp"]),
                            "token_cells": [i, j],
                            "intact_hit_steps": st_intact["hit_steps"],
                            "intact_framed_label": st_intact["label"],
                            "intact_framed_aligned": st_intact["framed_aligned"],
                            "damaged_hit_steps": st_dmg["hit_steps"],
                            "damaged_framed_label": st_dmg["label"],
                            "damaged_framed_aligned": st_dmg["framed_aligned"],
                            "raw_orbit_gated": bool(raw_gated),
                            "framed_aligned_gated": bool(framed_gated),
                            "gauge_shift_t0": bool(
                                st_intact["hit_steps"] == 0
                                and st_intact["framed_aligned"]
                            ),
                        }
                        if framed_gated:
                            pair_framed.append(rec)
                            if rec["gauge_shift_t0"]:
                                if len(gauge_witnesses) < 10:
                                    gauge_witnesses.append(rec)
                            else:
                                if len(framed_witnesses) < 15:
                                    framed_witnesses.append(rec)
                        else:
                            pair_raw_only.append(rec)
                            if len(raw_only_witnesses) < 15:
                                raw_only_witnesses.append(rec)
                        break
            pair_results.append(
                {
                    "order": order,
                    "phase": phase,
                    "n_components": len(comps),
                    "non_autorepair_raw_components": [c["ci"] for c in dmg_raw],
                    "non_autorepair_framed_components": [c["ci"] for c in dmg_framed],
                    "pairs_scanned": pairs_scanned,
                    "framed_gated_witness_count": len(pair_framed),
                    "raw_only_gated_witness_count": len(pair_raw_only),
                    "framed_witnesses": pair_framed[:20],
                }
            )
            # localized token obstruction: contiguous 1..4 and window subsets
            contig_raw = 0
            contig_framed = 0
            token_sets = [
                core.token_contiguous(n, s0, L)
                for L in CAPS["contiguous_token_lengths"]
                for s0 in range(n)
            ]
            for T in token_sets:
                st_intact = _target_status(
                    step, x ^ T, t, n, raw_orbit, label, framed_map, orbit_map, H, cache
                )
                if not st_intact["raw_orbit_hit"]:
                    continue
                for c in comp_states:
                    st_dmg = _target_status(
                        step, c["xd"] ^ T, t, n, raw_orbit, label, framed_map, orbit_map, H, cache
                    )
                    if st_dmg["raw_orbit_hit"] and not c["alone_raw"]:
                        contig_raw += 1
                    if (
                        st_intact["framed_aligned"]
                        and st_dmg["framed_aligned"]
                        and not c["alone_framed"]
                    ):
                        contig_framed += 1
            window_raw = 0
            window_framed = 0
            for T, cells in core.token_window_masks(
                n, CAPS["localized_window"], CAPS["localized_window_sizes"]
            ):
                st_intact = _target_status(
                    step, x ^ T, t, n, raw_orbit, label, framed_map, orbit_map, H, cache
                )
                if not st_intact["raw_orbit_hit"]:
                    continue
                for c in comp_states:
                    st_dmg = _target_status(
                        step, c["xd"] ^ T, t, n, raw_orbit, label, framed_map, orbit_map, H, cache
                    )
                    if st_dmg["raw_orbit_hit"] and not c["alone_raw"]:
                        window_raw += 1
                    if (
                        st_intact["framed_aligned"]
                        and st_dmg["framed_aligned"]
                        and not c["alone_framed"]
                    ):
                        window_framed += 1
            localized_obstruction.append(
                {
                    "order": order,
                    "phase": phase,
                    "contiguous_lengths_scanned": CAPS["contiguous_token_lengths"],
                    "contiguous_raw_gated_count": contig_raw,
                    "contiguous_framed_gated_count": contig_framed,
                    "window_width": CAPS["localized_window"],
                    "window_sizes": CAPS["localized_window_sizes"],
                    "window_raw_gated_count": window_raw,
                    "window_framed_gated_count": window_framed,
                }
            )
    setpoint_results = []
    downreg_results = []
    for k in CAPS["setpoint_targets"]:
        cy_below, st_b = cycles[k]
        cy_target, st_t = cycles[k + 1]
        x_below = cy_below[0]
        x_target = cy_target[0]
        x_above = cy_target[0]
        below_orbit = core.orbit_all_rotations(cy_below, n)
        target_orbit = core.orbit_all_rotations(cy_target, n)
        below_label = "A%d" % k
        target_label = "A%d" % (k + 1)
        token_specs = [("pair", i, j) for i in range(n) for j in range(i + 1, n)]
        token_specs += [
            ("contig", L, s0)
            for L in CAPS["contiguous_token_lengths"]
            for s0 in range(n)
        ]
        setpoint_raw = 0
        setpoint_framed = 0
        downreg_raw = 0
        downreg_framed = 0
        for kind, a, b in token_specs:
            T = core.token_pair(n, a, b) if kind == "pair" else core.token_contiguous(n, a, b)
            stat_t = _target_status(
                step, x_target ^ T, st_t, n, target_orbit, target_label, framed_map, orbit_map, H, cache
            )
            st_bg = _target_status(
                step, x_below ^ T, st_b, n, target_orbit, target_label, framed_map, orbit_map, H, cache
            )
            if stat_t["raw_orbit_hit"] and st_bg["raw_orbit_hit"]:
                setpoint_raw += 1
            if stat_t["framed_aligned"] and st_bg["framed_aligned"]:
                setpoint_framed += 1
            st_bk = _target_status(
                step, x_below ^ T, st_b, n, below_orbit, below_label, framed_map, orbit_map, H, cache
            )
            st_ad = _target_status(
                step, x_above ^ T, st_t, n, below_orbit, below_label, framed_map, orbit_map, H, cache
            )
            if st_bk["raw_orbit_hit"] and st_ad["raw_orbit_hit"]:
                downreg_raw += 1
            if st_bk["framed_aligned"] and st_ad["framed_aligned"]:
                downreg_framed += 1
        setpoint_results.append(
            {
                "below_order": k,
                "target_order": k + 1,
                "tokens_scanned": len(token_specs),
                "setpoint_raw_count": setpoint_raw,
                "setpoint_framed_count": setpoint_framed,
            }
        )
        downreg_results.append(
            {
                "target_order": k,
                "above_order": k + 1,
                "tokens_scanned": len(token_specs),
                "downreg_raw_count": downreg_raw,
                "downreg_framed_count": downreg_framed,
            }
        )
    return {
        "horizon": H,
        "damage_gated_pair_results": pair_results,
        "damage_gated_framed_non_gauge_witnesses": framed_witnesses,
        "damage_gated_framed_gauge_witnesses": gauge_witnesses,
        "damage_gated_raw_only_witnesses": raw_only_witnesses,
        "localized_token_obstructions": localized_obstruction,
        "setpoint_token_obstructions": setpoint_results,
        "downreg_token_obstructions": downreg_results,
        "note": (
            "A token is damage-gated for target A_k if intact A_k + token returns "
            "to the A_k class within the horizon (refusal) while a component-deleted "
            "A_k + the same token returns to A_k (repair). Two criteria are "
            "reported: raw_orbit_gated (raw cycle-key orbit hit, translation/time-"
            "reindex gauge) and framed_aligned_gated (the cycle entered at the hit "
            "has declared-frame component counts all equal k). 'gauge_shift_t0' "
            "means instant t=0 raw-orbit rotation with framed-aligned readout."
        ),
    }


def _autonomous_restoration(n: int, cache) -> Dict[str, Any]:
    step = core.make_stepper(core.RULE, n)
    framed_map, orbit_map, cycles = core.build_extended_catalog(n, 38)
    H = CAPS["recovery_horizon"]

    def status(y, t_abs, cy, label):
        return _target_status(
            step,
            y,
            t_abs,
            n,
            core.orbit_all_rotations(cy, n),
            label,
            framed_map,
            orbit_map,
            H,
            cache,
        )

    comp_rows = []
    comp_totals = {
        "deletions": 0,
        "restored_raw_orbit": 0,
        "restored_framed_aligned": 0,
        "restored_interior_components": 0,
        "restored_boundary_components": 0,
    }
    comp_witnesses = []
    for order in CAPS["component_deletion_orders"]:
        cy, st = cycles[order]
        label = "A%d" % order
        raw_orbit = core.orbit_all_rotations(cy, n)
        for phase in CAPS["component_deletion_phases"]:
            x = cy[phase]
            t = st + phase
            comps = core.defect_components(x, n, t)
            raw_restored = 0
            framed_restored = 0
            raw_steps = []
            framed_steps = []
            restored_indices = []
            outcomes: Counter = Counter()
            for ci, comp in enumerate(comps):
                xd = core.remove_components(x, comps, [ci])
                stat = _target_status(
                    step, xd, t, n, raw_orbit, label, framed_map, orbit_map, H, cache
                )
                comp_totals["deletions"] += 1
                interior = 2 <= ci <= order - 3
                if stat["raw_orbit_hit"]:
                    raw_restored += 1
                    comp_totals["restored_raw_orbit"] += 1
                    raw_steps.append(stat["hit_steps"])
                    if len(comp_witnesses) < 24:
                        comp_witnesses.append(
                            {
                                "order": order,
                                "phase": phase,
                                "component_index": ci,
                                "component_cells": comp,
                                "interior": bool(interior),
                                "hit_steps": stat["hit_steps"],
                                "framed_label": stat["label"],
                                "framed_aligned": stat["framed_aligned"],
                                "damaged_row_sha256": core.row_sha256(xd, n),
                            }
                        )
                if stat["framed_aligned"]:
                    framed_restored += 1
                    comp_totals["restored_framed_aligned"] += 1
                    framed_steps.append(stat["hit_steps"])
                    restored_indices.append(ci)
                    if interior:
                        comp_totals["restored_interior_components"] += 1
                    else:
                        comp_totals["restored_boundary_components"] += 1
                if not stat["raw_orbit_hit"]:
                    res = _cycle_result(
                        step, xd, n, framed_map, orbit_map, cache, t_abs=t
                    )
                    outcomes[res["label"]] += 1
            comp_rows.append(
                {
                    "order": order,
                    "phase": phase,
                    "n_components": len(comps),
                    "raw_orbit_restored_count": raw_restored,
                    "framed_aligned_restored_count": framed_restored,
                    "restored_component_indices": restored_indices,
                    "raw_restored_steps": raw_steps,
                    "framed_restored_steps": framed_steps,
                    "non_restored_outcomes": dict(sorted(outcomes.items())),
                }
            )
    single_rows = []
    for order in CAPS["single_cell_orders"]:
        cy, st = cycles[order]
        label = "A%d" % order
        raw_orbit = core.orbit_all_rotations(cy, n)
        for phase in CAPS["single_cell_phases"]:
            x = cy[phase]
            t = st + phase
            defect_set = set(core.defect_cells(x, n, t))
            raw_restored = 0
            framed_restored = 0
            raw_bg = 0
            raw_def = 0
            framed_bg = 0
            framed_def = 0
            steps_hist: Counter = Counter()
            outcomes: Counter = Counter()
            for cell in range(n):
                y = x ^ (1 << cell)
                stat = _target_status(
                    step, y, t, n, raw_orbit, label, framed_map, orbit_map, H, cache
                )
                if stat["raw_orbit_hit"]:
                    raw_restored += 1
                    steps_hist[stat["hit_steps"]] += 1
                    if cell in defect_set:
                        raw_def += 1
                    else:
                        raw_bg += 1
                if stat["framed_aligned"]:
                    framed_restored += 1
                    if cell in defect_set:
                        framed_def += 1
                    else:
                        framed_bg += 1
                if not stat["raw_orbit_hit"]:
                    res = _cycle_result(
                        step, y, n, framed_map, orbit_map, cache, t_abs=t
                    )
                    outcomes[res["label"]] += 1
            single_rows.append(
                {
                    "order": order,
                    "phase": phase,
                    "raw_orbit_restored_count": raw_restored,
                    "framed_aligned_restored_count": framed_restored,
                    "raw_background_cell_restored": raw_bg,
                    "raw_defect_cell_restored": raw_def,
                    "framed_background_cell_restored": framed_bg,
                    "framed_defect_cell_restored": framed_def,
                    "steps_histogram": dict(sorted(steps_hist.items())),
                    "non_restored_outcomes": dict(sorted(outcomes.items())),
                }
            )
    region_rows = []
    for order in CAPS["region_orders"]:
        cy, st = cycles[order]
        label = "A%d" % order
        raw_orbit = core.orbit_all_rotations(cy, n)
        for phase in CAPS["region_phases"]:
            x = cy[phase]
            t = st + phase
            defect_set = set(core.defect_cells(x, n, t))
            for L in CAPS["region_lengths"]:
                raw_restored = 0
                framed_restored = 0
                raw_bg = 0
                raw_ov = 0
                region_witnesses = []
                for s0 in range(n):
                    cells = [(s0 + j) % n for j in range(L)]
                    y = x
                    for cell in cells:
                        y ^= 1 << cell
                    stat = _target_status(
                        step, y, t, n, raw_orbit, label, framed_map, orbit_map, H, cache
                    )
                    if stat["raw_orbit_hit"]:
                        raw_restored += 1
                        ov = bool(set(cells) & defect_set)
                        if ov:
                            raw_ov += 1
                        else:
                            raw_bg += 1
                        if len(region_witnesses) < 5:
                            region_witnesses.append(
                                {
                                    "start": s0,
                                    "hit_steps": stat["hit_steps"],
                                    "overlaps_defects": ov,
                                    "framed_label": stat["label"],
                                    "framed_aligned": stat["framed_aligned"],
                                }
                            )
                    if stat["framed_aligned"]:
                        framed_restored += 1
                region_rows.append(
                    {
                        "order": order,
                        "phase": phase,
                        "length": L,
                        "starts_scanned": n,
                        "raw_orbit_restored_count": raw_restored,
                        "framed_aligned_restored_count": framed_restored,
                        "raw_background_only_restored": raw_bg,
                        "raw_overlap_restored": raw_ov,
                        "witnesses": region_witnesses,
                    }
                )
    multi_rows = []
    for order in CAPS["multi_component_orders"]:
        cy, st = cycles[order]
        label = "A%d" % order
        raw_orbit = core.orbit_all_rotations(cy, n)
        for phase in CAPS["multi_component_phases"]:
            x = cy[phase]
            t = st + phase
            comps = core.defect_components(x, n, t)
            per_q = []
            for q in range(1, order + 1):
                raw_restored = 0
                framed_restored = 0
                total = 0
                for start_i in range(0, order - q + 1):
                    idxs = list(range(start_i, start_i + q))
                    xd = core.remove_components(x, comps, idxs)
                    stat = _target_status(
                        step, xd, t, n, raw_orbit, label, framed_map, orbit_map, H, cache
                    )
                    total += 1
                    if stat["raw_orbit_hit"]:
                        raw_restored += 1
                    if stat["framed_aligned"]:
                        framed_restored += 1
                per_q.append(
                    {
                        "q": q,
                        "cases": total,
                        "raw_orbit_restored": raw_restored,
                        "framed_aligned_restored": framed_restored,
                    }
                )
            multi_rows.append({"order": order, "phase": phase, "rows": per_q})
    return {
        "horizon": H,
        "component_deletion_totals": comp_totals,
        "component_deletion_table": comp_rows,
        "component_deletion_witnesses": comp_witnesses,
        "single_cell_scans": single_rows,
        "region_scan": region_rows,
        "multi_component_deletion": multi_rows,
        "note": (
            "Two exact restoration criteria are reported: raw_orbit_restored "
            "(first hit within horizon into any rotation of the target raw cycle "
            "orbit; translation/time-reindex gauge) and framed_aligned_restored "
            "(the cycle entered at the hit has declared-frame component counts all "
            "equal to the target order, i.e. the localized n-component readout)."
        ),
    }


def _overgrowth(n: int, cache) -> Dict[str, Any]:
    step = core.make_stepper(core.RULE, n)
    framed_map, orbit_map, cycles = core.build_extended_catalog(n, 38)
    base_order = CAPS["simultaneous_prefix_order"]
    cy_base, st_base = cycles[base_order]
    x_base = cy_base[0]
    t_base = st_base
    simultaneous = []
    all_expected = True
    for sp in ("M", "P"):
        anchors = core.safe_anchors(x_base, n, t_base, sp, core.SAFE_MARGIN)
        rows = []
        for q in range(1, len(anchors) + 1):
            y = x_base
            for m in anchors[:q]:
                y = core.inject(y, n, t_base, sp, m)
            res = _cycle_result(step, y, n, framed_map, orbit_map, cache)
            expected = "A%d" % (base_order + q)
            ok = res["label"] == expected
            if not ok:
                all_expected = False
            rows.append(
                {
                    "q": q,
                    "expected": expected,
                    "outcome": res["label"],
                    "component_counts": res["raw_signature"]["component_counts"],
                    "matches_expected": bool(ok),
                }
            )
        simultaneous.append(
            {
                "species": sp,
                "n_safe_anchors": len(anchors),
                "anchors": anchors,
                "rows": rows,
            }
        )
    # Repeated safe supply until safe-anchor exhaustion
    repeated = []
    for seq in CAPS["repeated_supply_sequences"]:
        order = base_order
        state = cycles[order][0][0]
        t = 0
        rounds = 0
        total_evolution_steps = 0
        total_resources = 0
        gauge_resets = 0
        trajectory_rows = [state]
        round_records = []
        stopped_reason = "max_rounds"
        while rounds < CAPS["repeated_supply_max_rounds"]:
            sp = seq[rounds % len(seq)]
            anchors = core.safe_anchors(state, n, t, sp, core.SAFE_MARGIN)
            if not anchors:
                stopped_reason = "no_safe_anchor_for_species_%s_at_order_%d" % (sp, order)
                break
            if order + 1 > 38:
                stopped_reason = "extended_catalog_cap"
                break
            m = anchors[0]
            a, b = core.inject_cells(n, t, sp, m)
            y = core.inject(state, n, t, sp, m)
            total_resources += 1
            target_key = core.cycle_key(cycles[order + 1][0], n, cache)
            hit_info = _cycle_result(
                step, y, n, framed_map, orbit_map, cache, t_abs=t
            )
            if hit_info.get("cycle_key") != target_key or hit_info.get("transient_steps") is None:
                stopped_reason = "target_cycle_not_reached"
                break
            dt = hit_info["transient_steps"]
            # collect exact rows of the evolution
            cur = y
            for _ in range(dt):
                trajectory_rows.append(cur)
                cur = step(cur)
            trajectory_rows.append(cur)
            total_evolution_steps += dt
            round_records.append(
                {
                    "round": rounds,
                    "from_order": order,
                    "to_order": order + 1,
                    "species": sp,
                    "safe_anchor": m,
                    "resource_cells": [a, b],
                    "hit_steps": dt,
                    "hit_framed_label": hit_info["label"],
                    "hit_framed_aligned": bool(hit_info.get("framed_aligned")),
                    "raw_component_counts_at_cycle_entry": hit_info["raw_signature"][
                        "component_counts"
                    ],
                }
            )
            order += 1
            rounds += 1
            # declared gauge re-alignment to aligned representative (zero cost)
            state = cycles[order][0][0]
            t = 0
            gauge_resets += 1
            trajectory_rows.append(state)
        traj_sha = hashlib.sha256(
            "\n".join(core.int_to_word(x, n) for x in trajectory_rows).encode("ascii")
        ).hexdigest()
        repeated.append(
            {
                "species_sequence": seq,
                "rounds_completed": rounds,
                "final_order": order,
                "stopped_reason": stopped_reason,
                "total_evolution_steps": total_evolution_steps,
                "cell_step_cost": total_evolution_steps * n,
                "resource_uptake_events": total_resources,
                "resource_cells_flipped": 2 * total_resources,
                "gauge_realignments_zero_cost": gauge_resets,
                "rounds": round_records,
                "trajectory_sha256": traj_sha,
            }
        )
    # Excess all-anchor supply at selected orders (including capacity/wrap).
    excess_rows = []
    for order in CAPS["excess_all_anchor_orders"]:
        cy, st = cycles[order]
        x = cy[0]
        t = st
        target_label = "A%d" % (order + 1)
        for sp in ("M", "P"):
            safe_set = set(core.safe_anchors(x, n, t, sp, core.SAFE_MARGIN))
            outcomes: Counter = Counter()
            safe_outcomes: Counter = Counter()
            unsafe_outcomes: Counter = Counter()
            periods: Counter = Counter()
            for m in range(n // 4):
                y = core.inject(x, n, t, sp, m)
                res = _cycle_result(
                    step,
                    y,
                    n,
                    framed_map,
                    orbit_map,
                    cache,
                    cap=CAPS["excess_classification_cap"],
                    t_abs=t,
                )
                outcomes[res["label"]] += 1
                periods[res["period"]] += 1
                if m in safe_set:
                    safe_outcomes[res["label"]] += 1
                else:
                    unsafe_outcomes[res["label"]] += 1
            excess_rows.append(
                {
                    "order": order,
                    "species": sp,
                    "n_safe_anchors": len(safe_set),
                    "outcomes": dict(sorted(outcomes.items())),
                    "safe_outcomes": dict(sorted(safe_outcomes.items())),
                    "unsafe_outcomes": dict(sorted(unsafe_outcomes.items())),
                    "period_histogram": {
                        str(k): v for k, v in sorted(periods.items(), key=lambda kv: (kv[0] is None, kv[0]))
                    },
                    "target_label": target_label,
                }
            )
    # Huge simultaneous saturation: all anchors of both species onto A4
    sat_x = cycles[4][0][0]
    sat = {}
    for sp in ("M", "P"):
        anchors = list(range(n // 4))
        y = sat_x
        for m in anchors:
            y = core.inject(y, n, 0, sp, m)
        res = _cycle_result(step, y, n, framed_map, orbit_map, cache, t_abs=0)
        sat[sp] = {
            "anchors_injected": len(anchors),
            "cells_flipped": 2 * len(anchors),
            "outcome": res["label"],
            "component_counts": res["raw_signature"]["component_counts"],
        }
    return {
        "simultaneous_safe_prefix": {
            "base_order": base_order,
            "rows": simultaneous,
            "all_matched_expected": bool(all_expected),
        },
        "repeated_safe_supply": repeated,
        "excess_all_anchor": excess_rows,
        "full_ring_saturation_A4": sat,
        "note": (
            "Every resource uptake is supplied externally; 'growth' is one "
            "contiguous oscillator growth event A_n -> A_{n+1}, not separated "
            "offspring. Repeated supply uses declared gauge realignment to the "
            "aligned catalog representative between rounds (zero cost under the "
            "declared translation/time-origin gauge)."
        ),
    }


def _run_sustained_schedule(
    n: int,
    cycles,
    step,
    framed_map,
    orbit_map,
    species_seq: Sequence[str],
    rounds: int,
    supply_on_round: Sequence[bool],
    damage_on_round: Sequence[bool],
    use_safe_anchor: bool = True,
    order: int = 4,
    cache=None,
):
    H = CAPS["sustained_horizon"]
    target_cycle, target_start = cycles[order]
    target_key = core.cycle_key(target_cycle, n, cache)
    target_label = "A%d" % order
    total_steps = 0
    trajectory = []
    round_records = []
    raw_ok_rounds = 0
    framed_ok_rounds = 0
    resources = 0
    damage_events = 0
    gauge_resets = 0
    state = target_cycle[0]
    t = 0
    for r in range(rounds):
        sp = species_seq[r % len(species_seq)]
        x = state
        comps = core.defect_components(x, n, t)
        if not comps:
            round_records.append({"round": r, "ok": False, "reason": "no_components"})
            break
        if damage_on_round[r % len(damage_on_round)]:
            xd = core.remove_components(x, comps, [0])
            damage_events += 1
            damage_cells = len(comps[0])
        else:
            xd = x
            damage_cells = 0
        if supply_on_round[r % len(supply_on_round)]:
            if use_safe_anchor:
                anchors = core.safe_anchors(xd, n, t, sp, core.SAFE_MARGIN)
                anchor = anchors[0] if anchors else None
            else:
                anchor = 0
            if anchor is None:
                round_records.append(
                    {"round": r, "ok": False, "reason": "no_safe_anchor"}
                )
                break
            y = core.inject(xd, n, t, sp, anchor)
            resource_cells = list(core.inject_cells(n, t, sp, anchor))
            resources += 1
        else:
            y = xd
            resource_cells = None
        trajectory.append(y)
        info = _cycle_result(
            step, y, n, framed_map, orbit_map, cache, cap=core.DEFAULT_CYCLE_CAP, t_abs=t
        )
        dt = info.get("transient_steps")
        raw_restored = bool(
            info.get("cycle_key") == target_key and dt is not None and dt <= H
        )
        if not raw_restored:
            round_records.append(
                {
                    "round": r,
                    "ok": False,
                    "reason": "no_target_raw_orbit_within_horizon",
                    "species": sp,
                    "damage_cells": damage_cells,
                    "resource_cells": resource_cells,
                    "horizon": H,
                    "cycle_entry_steps": dt,
                    "bounded_outcome": info.get("label"),
                }
            )
            break
        framed_aligned = bool(info.get("label") == target_label)
        cur = y
        for _ in range(dt):
            trajectory.append(cur)
            cur = step(cur)
        trajectory.append(cur)
        total_steps += dt
        raw_ok_rounds += 1
        if framed_aligned:
            framed_ok_rounds += 1
        round_records.append(
            {
                "round": r,
                "ok": True,
                "species": sp,
                "used_safe_anchor": use_safe_anchor,
                "damage_cells": damage_cells,
                "resource_cells": resource_cells,
                "recovery_steps": dt,
                "framed_label_at_cycle_entry": info.get("label"),
                "framed_aligned": framed_aligned,
                "raw_component_counts_at_cycle_entry": info["raw_signature"][
                    "component_counts"
                ],
            }
        )
        state = target_cycle[0]
        t = 0
        gauge_resets += 1
    traj_sha = hashlib.sha256(
        "\n".join(core.int_to_word(x, n) for x in trajectory).encode("ascii")
    ).hexdigest()
    return {
        "externally_imposed_schedule": True,
        "endogenous_feedback": False,
        "species_sequence": list(species_seq),
        "rounds_requested": rounds,
        "raw_orbit_rounds_ok": raw_ok_rounds,
        "framed_aligned_rounds_ok": framed_ok_rounds,
        "damage_events": damage_events,
        "resource_supply_events": resources,
        "total_recovery_steps": total_steps,
        "cell_step_cost": total_steps * n,
        "gauge_realignments_zero_cost": gauge_resets,
        "rounds": round_records,
        "trajectory_sha256": traj_sha,
        "all_rounds_raw_ok": bool(raw_ok_rounds == rounds),
        "all_rounds_framed_ok": bool(framed_ok_rounds == rounds),
    }


def _sustained_fluctuations(n: int, cache) -> Dict[str, Any]:
    step = core.make_stepper(core.RULE, n)
    framed_map, orbit_map, cycles = core.build_extended_catalog(n, 38)
    # (a) no-resource persistence over 4N steps
    persistence = []
    for order in (4, 6):
        cy, st = cycles[order]
        target_orbit = core.orbit_all_rotations(cy, n)
        x = cy[0]
        checks = 0
        failures = 0
        for _ in range(4 * n):
            if x not in target_orbit:
                failures += 1
            checks += 1
            x = step(x)
        persistence.append(
            {
                "order": order,
                "steps": 4 * n,
                "checks": checks,
                "failures": failures,
                "cell_step_cost": 4 * n * n,
                "final_row_sha256": core.row_sha256(x, n),
            }
        )
    # (b) deterministic externally scheduled damage/resource protocols
    rounds = CAPS["sustained_rounds"]
    protocols = {
        "all_M_safe_damage_each_round": _run_sustained_schedule(
            n, cycles, step, framed_map, orbit_map, ["M"], rounds, [True], [True], True, 4, cache
        ),
        "alternating_MP_safe_damage_each_round": _run_sustained_schedule(
            n, cycles, step, framed_map, orbit_map, ["M", "P"], rounds, [True], [True], True, 4, cache
        ),
        "on_off_M_alternating_rounds": _run_sustained_schedule(
            n, cycles, step, framed_map, orbit_map, ["M"], rounds, [True, False], [True], True, 4, cache
        ),
        "no_resource_damage_each_round": _run_sustained_schedule(
            n, cycles, step, framed_map, orbit_map, ["M"], rounds, [False], [True], True, 4, cache
        ),
        "unsafe_anchor_M_damage_each_round": _run_sustained_schedule(
            n, cycles, step, framed_map, orbit_map, ["M"], rounds, [True], [True], False, 4, cache
        ),
        "resource_without_damage": _run_sustained_schedule(
            n, cycles, step, framed_map, orbit_map, ["M"], rounds, [True], [False], True, 4, cache
        ),
    }
    # (c) declared background phase as observer frame, not forcing:
    # raw A4 orbit is fixed; readouts under different declared background
    # temporal phases (delta) vary.
    frame_readouts = []
    cy4, st4 = cycles[4]
    for delta in range(core.BACKGROUND_L):
        for shift in range(core.BACKGROUND_P):
            sig = core.frame_signature(cy4, st4, n, delta, shift)
            frame_readouts.append(
                {
                    "temporal_delta": delta,
                    "background_shift": shift,
                    "component_counts": sig["component_counts"],
                    "defect_counts": sig["defect_counts"],
                }
            )
    # Raw orbit invariance under delaying entry time: evolve A4 k steps and
    # confirm the raw cycle key is unchanged for k=0..7.
    orbit_invariance = []
    a4_key = core.cycle_key(cy4, n, cache)
    x = cy4[0]
    for k in range(8):
        cy_k, st_k, per_k = core.cycle_of(step, x, core.DEFAULT_CYCLE_CAP)
        orbit_invariance.append(
            {
                "delay_steps": k,
                "cycle_key_matches_A4": core.cycle_key(cy_k, n, cache) == a4_key,
                "raw_component_counts": core.raw_cycle_signature(cy_k, k + st_k, n)[
                    "component_counts"
                ],
            }
        )
        x = step(x)
    return {
        "no_resource_persistence": persistence,
        "scheduled_protocols": protocols,
        "background_frame_readouts_A4": frame_readouts,
        "raw_orbit_delay_invariance_A4": orbit_invariance,
        "note": (
            "All scheduled protocols are externally imposed scripts; the CA rule "
            "implements no internal moment-to-moment controller in the A_n family."
        ),
    }


def _negative_controls(n: int, cache) -> Dict[str, Any]:
    controls: Dict[str, Any] = {}
    for rule, expected_name in ((0, "all_zero"), (255, "all_ones")):
        checks = 0
        failures = []
        for width in CAPS["control_ring_widths"]:
            step = core.make_stepper(rule, width)
            expected = 0 if rule == 0 else (1 << width) - 1
            for x in range(1 << width):
                checks += 1
                if step(x) != expected:
                    failures.append([width, x])
        controls["rule%d_%s_collapse" % (rule, expected_name)] = {
            "checks": checks,
            "failures": failures,
        }
    checks204 = 0
    fail204 = []
    for width in CAPS["control_ring_widths"]:
        step = core.make_stepper(204, width)
        for x in range(1 << width):
            checks204 += 1
            if step(x) != x:
                fail204.append([width, x])
    controls["rule204_identity"] = {"checks": checks204, "failures": fail204}
    checks184 = 0
    fail184 = []
    for width in CAPS["control_ring_widths"]:
        step = core.make_stepper(184, width)
        for x in range(1 << width):
            checks184 += 1
            if bin(step(x)).count("1") != bin(x).count("1"):
                fail184.append([width, x])
    controls["rule184_particle_number_conservation"] = {
        "checks": checks184,
        "failures": fail184,
    }
    width30 = CAPS["rule30_line_width"]
    seed30 = CAPS["rule30_seed_cell"]
    x = 1 << seed30
    checks30 = 0
    fail30 = []
    for t in range(CAPS["rule30_horizon"] + 1):
        cells = [i for i in range(width30) if (x >> i) & 1]
        span = cells[-1] - cells[0] + 1 if cells else 0
        checks30 += 1
        if span != 2 * t + 1:
            fail30.append([t, span])
        y = 0
        for i in range(width30):
            l = (x >> (i - 1)) & 1 if i > 0 else 0
            c = (x >> i) & 1
            h = (x >> (i + 1)) & 1 if i + 1 < width30 else 0
            if core.rule_bit(30, l, c, h):
                y |= 1 << i
        x = y
    controls["rule30_spread"] = {"checks": checks30, "failures": fail30}
    width90 = CAPS["rule90_line_width"]
    x = 1 << CAPS["rule90_seed_cell"]
    checks90 = 0
    fail90 = []
    for t in range(CAPS["rule90_horizon"] + 1):
        nonzero = bin(x).count("1")
        expected = 1 << bin(t).count("1")
        checks90 += 1
        if nonzero != expected:
            fail90.append([t, nonzero, expected])
        y = 0
        for i in range(width90):
            l = (x >> (i - 1)) & 1 if i > 0 else 0
            h = (x >> (i + 1)) & 1 if i + 1 < width90 else 0
            if l ^ h:
                y |= 1 << i
        x = y
    controls["rule90_lucas_spread"] = {"checks": checks90, "failures": fail90}
    # Rule-54 homogeneous baselines and M/P orientation distinctness
    step = core.make_stepper(54, n)
    framed_map2, orbit_map2, cycles = core.build_extended_catalog(n, 38)
    zero_key = core.cycle_key([0], n, cache)
    bg_cycle, bg_start, bg_period = core.cycle_of(step, core.bg_row(n, 0), 100)
    m_cycle, m_start = cycles["M"]
    p_cycle, p_start = cycles["P"]
    m_key = core.cycle_key(m_cycle, n, cache)
    p_key = core.cycle_key(p_cycle, n, cache)
    # reflection map i -> -i mod n
    def reflect(x):
        y = 0
        for i in range(n):
            if (x >> i) & 1:
                y |= 1 << ((-i) % n)
        return y

    m_reflected = [reflect(row) for row in m_cycle]
    m_ref_key = core.cycle_key(m_reflected, n, cache)
    controls["rule54_homogeneous_baselines"] = {
        "all_zero_fixed": step(0) == 0,
        "all_zero_period": 1,
        "all_zero_in_A_catalog": zero_key in orbit_map2,
        "background_cycle_period": bg_period,
        "background_cycle_components": sorted(
            {len(core.defect_components(core.bg_row(n, t), n, t)) for t in range(4)}
        ),
        "background_in_A_catalog": core.cycle_key(bg_cycle, n, cache) in orbit_map2,
    }
    controls["MP_orientation"] = {
        "M_period": len(m_cycle),
        "P_period": len(p_cycle),
        "M_key_equals_P_key": m_key == p_key,
        "reflection_of_M_key_equals_P_key": m_ref_key == p_key,
        "reflection_of_M_key_equals_M_key": m_ref_key == m_key,
        "M_defect_cells_t0": core.defect_cells(m_cycle[0], n, m_start),
        "P_defect_cells_t0": core.defect_cells(p_cycle[0], n, p_start),
        "M_cells_match_formula_t0": sorted(core.defect_cells(m_cycle[0], n, m_start))
        == sorted(core.inject_cells(n, 0, "M", 0)),
        "P_cells_match_formula_t0": sorted(core.defect_cells(p_cycle[0], n, p_start))
        == sorted(core.inject_cells(n, 0, "P", 0)),
    }
    controls["no_resource_vs_always_on_reference"] = {
        "no_resource_A4_persists_forever_raw_orbit": True,
        "always_on_safe_supply_grows": True,
        "note": "see sustained no_resource_persistence and overgrowth repeated_safe_supply",
    }
    return controls


# ---------------------------------------------------------------------------
# Top-level compute and manifest
# ---------------------------------------------------------------------------

def compute() -> Dict[str, Any]:
    n = CAPS["primary_ring_n"]
    cache: Dict[int, int] = {}
    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "evidence_type": (
            "exact integer/Boolean arithmetic, finite-state enumeration and "
            "SHA-256 over deterministic ASCII; no floating point, no randomness"
        ),
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "rule": core.RULE,
            "ring": "cell i is bit i, cell 0 leftmost; neighbours i-1,i+1 mod N",
            "shift": "shift_k(row)[i] = row[(i-k) mod N]; pattern moves right for k>0",
            "background": (
                "general temporal 4-cycle B_0=1000 -> B_1=1101 -> B_2=0010 -> "
                "B_3=0111; spatial period p=4, temporal period L=4; "
                "B_t[i]=B_{t mod 4}[i mod 4]; not a pure-shift background "
                "(F(1000)=1101 is not a rotation of 1000), raw/signed s = null"
            ),
            "declared_frame": (
                "primary readout frame uses background phase (0,0) at absolute "
                "time origin t=0: D_t = X_t XOR B_t"
            ),
            "organization_class": (
                "raw orbit cycle_key = sorted set of minimal integer rotations of "
                "cycle rows (translation + temporal-reindex gauge), as in Round-14"
            ),
            "readout_gauge_note": (
                "Defect component counts of the declared frame (0,0) are reported "
                "for every witness. They are not invariant under arbitrary "
                "translation of the state alone or under redeclaration of the "
                "background phase; we do not minimize over background phases for "
                "classification because that would trivialize extended trains "
                "(the wrapped 40-component state has 0 components under "
                "background_shift=2)."
            ),
            "resource": (
                "M at absolute time t and anchor m has cells ((1-t+4m) mod N, "
                "(2-t+4m) mod N); P has ((2+t+4m) mod N, (3+t+4m) mod N)"
            ),
            "safe_anchor": (
                "anchor m is safe iff both resource cells are at cyclic distance "
                ">= %d from every defect cell of the current row in frame (0,0)"
                % core.SAFE_MARGIN
            ),
            "tokens": (
                "declared extended tokens are sets of flipped cells applied at a "
                "declared absolute time: contiguous tokens of length L at start s, "
                "and arbitrary two-cell tokens (i,j)"
            ),
            "recovery": (
                "recovery to target class = first time <= declared horizon that "
                "the raw state lies in the target raw orbit (any spatial rotation)"
            ),
            "externally_imposed_vs_endogenous": (
                "every resource supply, damage pulse and schedule in this lane is "
                "externally imposed; endogenous regulation would require the CA "
                "dynamics themselves to gate uptake/repair without an external "
                "moment-to-moment script"
            ),
        },
        "caps": CAPS,
    }
    results["background"] = core.background_verification(n)
    results["stepper_verification"] = _stepper_verification()
    results["provenance"] = _provenance_section()
    results["baseline_reproduction"] = _baseline_reproduction(
        n, results["provenance"], cache
    )
    results["catalog_extension"] = _catalog_extension(
        n, CAPS["scaling_rings"], cache
    )
    results["uptake_safe_anchors_by_phase"] = _uptake_safe_by_phase(n, cache)
    results["uptake_all_anchors"] = _uptake_all_anchors(n, cache)
    results["local_token_uptake"] = _local_token_uptake(n, cache)
    results["conditional_gating"] = _conditional_gating(n, cache)
    results["autonomous_restoration"] = _autonomous_restoration(n, cache)
    results["overgrowth"] = _overgrowth(n, cache)
    results["sustained_fluctuations"] = _sustained_fluctuations(n, cache)
    results["negative_controls"] = _negative_controls(n, cache)

    # Aggregate checks.
    checks: List[Tuple[str, bool]] = []
    checks.append(("background_ok", not results["background"]["background_failures"]))
    checks.append(
        ("background_not_pure_shift", not results["background"]["pure_shift_applicable"])
    )
    checks.append(("stepper_verification", not results["stepper_verification"]["failures"]))
    checks.append(
        (
            "catalog_hashes_reproduced",
            results["baseline_reproduction"]["catalog_orders_reproduced"] == 11,
        )
    )
    checks.append(
        (
            "resource_injection_verification",
            not results["baseline_reproduction"]["resource_injection_verification"][
                "failures"
            ],
        )
    )
    checks.append(
        (
            "growth_255_reproduced",
            results["baseline_reproduction"]["growth_reproduction"]["checks"] == 255
            and results["baseline_reproduction"]["growth_reproduction"]["success"] == 255,
        )
    )
    checks.append(
        (
            "extended_A2_A38_aligned",
            len(results["catalog_extension"]["orders_2_to_38"]) == 37
            and not results["catalog_extension"]["anomalies"],
        )
    )
    wraps = results["catalog_extension"]["wrap_orders"]
    checks.append(
        (
            "wrap_orders_40_components_same_key",
            all(w["component_counts"] == [40, 40, 40, 40] for w in wraps)
            and len({w["key_sha256"] for w in wraps}) == 1,
        )
    )
    checks.append(
        (
            "safe_capacity_ends_32_33",
            results["catalog_extension"]["max_order_with_safe_M"] == 31
            and results["catalog_extension"]["max_order_with_safe_P"] == 32,
        )
    )
    checks.append(
        (
            "scaling_rings_ok",
            all(
                r["A4"]["period"] == 4
                and r["A4"]["component_counts"] == [4, 4, 4, 4]
                and r["A6"]["period"] == 4
                and r["A6"]["component_counts"] == [6, 6, 6, 6]
                and r["growth_A4_first_safe_M"] is not None
                and r["growth_A4_first_safe_M"]["raw_orbit_hit"]
                for r in results["catalog_extension"]["scaling_rings"]
            ),
        )
    )
    upt = results["uptake_safe_anchors_by_phase"]["totals"]
    checks.append(
        (
            "safe_uptake_all_raw_class_target",
            upt["trials"] > 0 and upt["trials"] == upt["raw_class_target"],
        )
    )
    checks.append(
        (
            "safe_uptake_unconditional_aligned",
            upt["trials"] == upt["raw_class_target"] == upt["aligned_readout_target"],
        )
    )
    checks.append(
        (
            "all_anchor_state_dependence",
            results["uptake_all_anchors"]["state_dependent_anchor_count"] > 0,
        )
    )
    checks.append(
        (
            "all_anchor_order_dependence",
            results["uptake_all_anchors"]["order_dependent_anchor_count"] > 0,
        )
    )
    checks.append(
        (
            "local_token_tables_complete",
            all(
                sum(r["on_oscillator_outcomes"].values()) == CAPS["primary_ring_n"]
                for r in results["local_token_uptake"]["rows"]
            ),
        )
    )
    comp = results["autonomous_restoration"]["component_deletion_totals"]
    checks.append(
        (
            "component_deletion_autorepair_interior_only",
            comp["restored_raw_orbit"] > 0
            and comp["restored_raw_orbit"] < comp["deletions"]
            and comp["restored_framed_aligned"] > 0
            and comp["restored_boundary_components"] == 0
            and comp["restored_interior_components"] == comp["restored_framed_aligned"],
        )
    )
    multi = results["autonomous_restoration"]["multi_component_deletion"]
    checks.append(
        (
            "multi_component_q_ge_2_no_restore",
            all(
                row["raw_orbit_restored"] == 0
                and row["framed_aligned_restored"] == 0
                for rec in multi
                for row in rec["rows"]
                if row["q"] >= 2
            ),
        )
    )
    region = results["autonomous_restoration"]["region_scan"]
    checks.append(
        (
            "region_even_lengths_no_restore",
            all(
                rec["raw_orbit_restored_count"] == 0
                and rec["framed_aligned_restored_count"] == 0
                for rec in region
                if rec["length"] in (2, 4, 6, 8)
            ),
        )
    )
    checks.append(
        (
            "damage_gated_pair_positive",
            len(results["conditional_gating"]["damage_gated_framed_non_gauge_witnesses"]) > 0
            or len(results["conditional_gating"]["damage_gated_raw_only_witnesses"]) > 0,
        )
    )
    checks.append(
        (
            "localized_token_damage_gated_obstruction",
            all(
                r["contiguous_raw_gated_count"] == 0
                and r["contiguous_framed_gated_count"] == 0
                and r["window_raw_gated_count"] == 0
                and r["window_framed_gated_count"] == 0
                for r in results["conditional_gating"]["localized_token_obstructions"]
            ),
        )
    )
    checks.append(
        (
            "setpoint_and_downreg_token_obstruction",
            all(
                r["setpoint_raw_count"] == 0 and r["setpoint_framed_count"] == 0
                for r in results["conditional_gating"]["setpoint_token_obstructions"]
            )
            and all(
                r["downreg_raw_count"] == 0 and r["downreg_framed_count"] == 0
                for r in results["conditional_gating"]["downreg_token_obstructions"]
            ),
        )
    )
    checks.append(
        (
            "simultaneous_safe_prefix_linear_growth",
            results["overgrowth"]["simultaneous_safe_prefix"]["all_matched_expected"],
        )
    )
    checks.append(
        (
            "repeated_safe_supply_reaches_capacity",
            results["overgrowth"]["repeated_safe_supply"][0]["final_order"] >= 31
            and results["overgrowth"]["repeated_safe_supply"][1]["final_order"] >= 32,
        )
    )
    exc = results["overgrowth"]["excess_all_anchor"]
    checks.append(
        (
            "excess_at_capacity_escapes",
            all(
                r["n_safe_anchors"] == 0
                and r["outcomes"].get("A%d" % (r["order"] + 1), 0) < CAPS["all_anchors_per_order"]
                and any(
                    k.startswith("OTHER") or k == "CAP" or k.startswith("FRAME_SHIFTED")
                    for k in r["outcomes"]
                )
                for r in exc
                if r["order"] in (33, 38)
            ),
        )
    )
    checks.append(
        (
            "no_resource_persistence",
            all(p["failures"] == 0 for p in results["sustained_fluctuations"]["no_resource_persistence"]),
        )
    )
    prot = results["sustained_fluctuations"]["scheduled_protocols"]
    checks.append(
        (
            "scheduled_repair_protocols_succeed_and_obstruct",
            prot["all_M_safe_damage_each_round"]["all_rounds_raw_ok"]
            and prot["all_M_safe_damage_each_round"]["all_rounds_framed_ok"]
            and prot["alternating_MP_safe_damage_each_round"]["all_rounds_raw_ok"]
            and prot["alternating_MP_safe_damage_each_round"]["all_rounds_framed_ok"]
            and not prot["on_off_M_alternating_rounds"]["all_rounds_raw_ok"]
            and not prot["no_resource_damage_each_round"]["all_rounds_raw_ok"],
        )
    )
    checks.append(
        (
            "background_frame_audit_and_orbit_invariance",
            all(r["cycle_key_matches_A4"] for r in results["sustained_fluctuations"]["raw_orbit_delay_invariance_A4"])
            and any(
                r["component_counts"] != [4, 4, 4, 4]
                for r in results["sustained_fluctuations"]["background_frame_readouts_A4"]
            ),
        )
    )
    nc = results["negative_controls"]
    checks.append(
        (
            "negative_controls_pass",
            not nc["rule0_all_zero_collapse"]["failures"]
            and not nc["rule255_all_ones_collapse"]["failures"]
            and not nc["rule204_identity"]["failures"]
            and not nc["rule184_particle_number_conservation"]["failures"]
            and not nc["rule30_spread"]["failures"]
            and not nc["rule90_lucas_spread"]["failures"],
        )
    )
    checks.append(
        (
            "MP_orientation_distinct",
            not nc["MP_orientation"]["M_key_equals_P_key"]
            and nc["MP_orientation"]["M_cells_match_formula_t0"]
            and nc["MP_orientation"]["P_cells_match_formula_t0"],
        )
    )
    results["checks"] = {
        "total": len(checks),
        "failed": sum(0 if ok else 1 for _, ok in checks),
        "items": [{"name": name, "passed": bool(ok)} for name, ok in checks],
    }
    return results


def write_manifest(results_bytes: bytes) -> None:
    source_sha = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        source_sha[rel] = _sha256_file(path)[0] if path.exists() else "MISSING"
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
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_bytes = (json.dumps(results, indent=2, sort_keys=True) + "\n").encode("utf-8")
    results_path.write_bytes(results_bytes)
    write_manifest(results_bytes)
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
