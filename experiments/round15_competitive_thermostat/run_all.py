"""Deterministic driver for Round-15 lane ``competitive-thermostat``.

Round-15 competitive thermostat probe.  The lane evaluates two systems with
exact finite-state arithmetic and SHA-256 hashing:

1. The Round-14 baseline Rule-54 general temporal-cycle family ``A_n`` (with
   free M/P resources).  We verify the background/catalog, demonstrate that
   safe resource uptake is *unconditional* on internal state, that fixed
   channel supply grows the oscillator without a set-point brake, and that a
   bounded scan over localized period-4 organizations finds **zero** exact
   refusals.  Rule-54 ``A_n`` therefore is not an endogenous thermostat in the
   declared sense (explicit negative result).

2. A declared 4-state radius-3 one-dimensional CA construct (not an ECA)
   whose local rule implements a set-point structure block of length 3 with
   internal-state-conditioned resource uptake/refusal, autonomous interior
   hole filling, boundary repair from ambient resources, overgrowth shedding
   and persistence under sustained deterministic fluctuation schedules.
   Exact witness tables, trajectories, hashes, causal-intervention separation
   and rule-variant ablations are recorded.

Writes ``data/results.json`` and ``manifest.json`` in this lane directory.
No floating point, no RNG, no sibling-lane imports.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import core

LANE = "round15_competitive_thermostat"
OWNER = "round15-competitive-thermostat"
ROUND = 15
COMMAND = "python3 -m experiments.round15_competitive_thermostat.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round15_competitive_thermostat.py"
LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

SOURCE_FILES = [
    "experiments/round15_competitive_thermostat/__init__.py",
    "experiments/round15_competitive_thermostat/core.py",
    "experiments/round15_competitive_thermostat/run_all.py",
    "experiments/round15_competitive_thermostat/notes.md",
    "experiments/round15_competitive_thermostat/claims.tsv",
    "tests/test_round15_competitive_thermostat.py",
]

PRIOR_RESULTS = "experiments/round14_competitive_hunt/data/results.json"
PRIOR_MANIFEST = "experiments/round14_competitive_hunt/manifest.json"

CAPS: Dict[str, Any] = {
    "rule54": {
        "rule": 54,
        "background_words": list(core.BACKGROUND_WORDS),
        "background_spatial_period": core.BACKGROUND_P,
        "background_temporal_period": core.BACKGROUND_L,
        "primary_ring_n": 80,
        "catalog_order_max": 20,
        "cycle_detection_cap": 1200,
        "catalog_cycle_cap": core.DEFAULT_CYCLE_CAP,
        "safe_anchor_margin": 8,
        "resource_species": ["M", "P"],
        "growth_orders_phase_all": list(range(2, 13)),
        "fixed_channel_rounds": 10,
        "fixed_channel_cycle_cap": 600,
        "fixed_channel_lab_sites": {"M": 33, "P": 42},
        "component_damage_order": 4,
        "component_damage_phases": [0, 1, 2, 3],
        "component_damage_cycle_cap": 1200,
        "interior_flip_cells_A4_phase0": [1, 3, 5, 7],
        "localized_refusal_scan": {
            "seed_window_cells": 12,
            "seed_cycle_cap": 120,
            "max_cycle_period": 4,
            "span_max": 20,
            "domain_labels": [[b, k] for b in range(4) for k in range(4) if (b, k) != (0, 0)],
            "domain_widths": list(range(1, 17)),
            "domain_cycle_cap": 200,
            "injection_cycle_cap": 6000,
        },
        "negative_control_widths": [1, 2, 3, 4, 5, 6],
    },
    "construct": {
        "states": core.CONSTRUCT_STATES,
        "radius": core.CONSTRUCT_RADIUS,
        "setpoint_length": core.CONSTRUCT_SETPOINT,
        "primary_ring_n": 24,
        "ring_scaling": [16, 24, 32, 40],
        "block_start_rule": "n//3",
        "P_injection_offset": -6,
        "M_injection_offset": 5,
        "P_batch_site_formula": "block_start-4-j mod n",
        "M_batch_site_formula": "block_start+5+j mod n",
        "excess_batch_k": [1, 2, 4, 8],
        "excess_batch_horizon": "2*n+30",
        "mixed_batch_k": 3,
        "continuous_excess_T": 160,
        "fluctuation_combined_T": 240,
        "alternating_schedule_T": 200,
        "repair_rounds": 12,
        "repair_horizon": 40,
        "injection_horizon": 30,
        "ablation_variants": [
            "full",
            "no_refusal",
            "no_repair",
            "no_hole_fill",
            "no_shedding",
            "radius2",
        ],
    },
}

CONVENTIONS = {
    "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
    "ring": "cell i is bit i, cell 0 leftmost; ring neighbours i-1,i+1 mod N",
    "rule54_background": (
        "general temporal 4-cycle B0=1000 -> B1=1101 -> B2=0010 -> B3=0111; "
        "B_t[i]=B_(t mod 4)[i mod 4]; p=4,L=4; F(1000)=1101 is not a spatial "
        "rotation of 1000 so pure-shift s is null; defect D_t = X_t XOR B_t"
    ),
    "rule54_resources": (
        "free one-component two-cell defects M_t(m)=((1-t+4m),(2-t+4m)) mod N "
        "and P_t(m)=((2+t+4m),(3+t+4m)) mod N; safe anchor margin 8"
    ),
    "rule54_gauge": (
        "cycle key is the sorted tuple of minimal integer rotations of all rows; "
        "translation and time-origin quotient; reflection not quotiented"
    ),
    "construct": (
        "DECLARED NON-ECA CONSTRUCT: 4 states {0 background, S=1 structure, "
        "M=2 left-moving resource, P=3 right-moving resource}; radius-3 "
        "7-cell local rule construct_decide (total on 4^7=16384 windows); "
        "all-zero background p=1,s=0,L=1; target class = exactly one cyclic "
        "S-run of length 3 and zero resource cells; organization-intact "
        "readout ignores environmental resources"
    ),
    "exactness": (
        "exact integer/Boolean finite-state arithmetic and SHA-256 over "
        "deterministic ASCII; finite caps; no asymptotic claims"
    ),
}

# ---------------------------------------------------------------------------
# Small utilities
# ---------------------------------------------------------------------------


def _sha256_file(path: Path) -> Tuple[str, int]:
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest(), len(data)


def _construct_flags(**overrides: Any) -> Dict[str, Any]:
    flags = dict(core.CONSTRUCT_DEFAULT_FLAGS)
    flags.update(overrides)
    return flags


def _construct_shift(x: int, n: int, k: int) -> int:
    y = 0
    for i in range(n):
        y |= core.construct_get(x, (i - k) % n, n) << (2 * i)
    return y


def _construct_sites(n: int, block_start: int, species: str, k: int) -> List[int]:
    if species == "P":
        return [(block_start - 4 - j) % n for j in range(k)]
    return [(block_start + 5 + j) % n for j in range(k)]


def _construct_inject(x: int, n: int, site: int, state: int) -> int:
    if core.construct_get(x, site, n) != core.C_BG:
        raise ValueError("injection site must be background")
    return core.construct_set(x, site, state, n)


def _construct_s_counts(x: int, n: int) -> Tuple[int, int]:
    s = sum(1 for i in range(n) if core.construct_get(x, i, n) == core.C_S)
    r = len(core.construct_resource_cells(x, n))
    return s, r


def _construct_run_signature(x: int, n: int) -> Dict[str, Any]:
    runs = core.construct_structure_runs(x, n)
    return {
        "structure_runs": ["%d..%d" % (r[0], r[-1]) for r in runs],
        "structure_run_lengths": [len(r) for r in runs],
        "max_s_run": core.construct_max_run(x, n),
        "resource_cells": len(core.construct_resource_cells(x, n)),
        "organization_intact": core.construct_organization_intact(x, n),
        "target_class": core.construct_is_target(x, n),
    }


def _construct_trajectory_summary(rows: Sequence[int], n: int) -> Dict[str, Any]:
    max_run = max(core.construct_max_run(x, n) for x in rows)
    steps_to_org = next(
        (i for i, x in enumerate(rows) if core.construct_organization_intact(x, n)),
        None,
    )
    steps_to_target = next(
        (i for i, x in enumerate(rows) if core.construct_is_target(x, n)), None
    )
    final = rows[-1]
    s0, r0 = _construct_s_counts(rows[0], n)
    s1, r1 = _construct_s_counts(final, n)
    return {
        "steps_simulated": len(rows) - 1,
        "initial_s_count": s0,
        "initial_resource_count": r0,
        "final_s_count": s1,
        "final_resource_count": r1,
        "max_s_run_over_trajectory": max_run,
        "steps_to_organization_intact": steps_to_org,
        "steps_to_target_class": steps_to_target,
        "final_organization_intact": core.construct_organization_intact(final, n),
        "final_target_class": core.construct_is_target(final, n),
        "final_words": core.construct_word(final, n),
        "trajectory_sha256": core.construct_rows_sha256(rows, n),
    }


# ---------------------------------------------------------------------------
# Provenance
# ---------------------------------------------------------------------------


def _provenance_section() -> Dict[str, Any]:
    rec: Dict[str, Any] = {}
    for rel in (PRIOR_RESULTS, PRIOR_MANIFEST):
        path = ROOT / rel
        sha, nbytes = _sha256_file(path)
        rec[rel] = {"sha256": sha, "bytes": nbytes}
    prior = json.loads((ROOT / PRIOR_RESULTS).read_text(encoding="utf-8"))
    orders = prior.get("organization_catalog", {}).get("orders", [])
    extracted = {
        "lane": prior.get("lane"),
        "round": prior.get("round"),
        "primary_ring_n": prior.get("caps", {}).get("primary_ring_n"),
        "A4_cycle_rows_sha256": prior.get("organization_witness_A4", {}).get("cycle_rows_sha256"),
        "A4_cycle_key_sha256": prior.get("organization_witness_A4", {}).get("cycle_key_sha256"),
        "prior_orders": [
            {
                "order": o.get("order"),
                "cycle_rows_sha256": o.get("cycle_rows_sha256"),
                "cycle_key_sha256": o.get("cycle_key_sha256"),
            }
            for o in orders
        ],
    }
    return {"files": rec, "extracted_read_only": extracted}


# ---------------------------------------------------------------------------
# Rule-54 baseline: background, catalog, unconditional uptake, obstructions
# ---------------------------------------------------------------------------


def _rule54_background_catalog(prior_extracted: Dict[str, Any]) -> Dict[str, Any]:
    n = CAPS["rule54"]["primary_ring_n"]
    bg = core.background_verification(n)
    stepper = core.verify_stepper_rules([54, 0, 255, 204, 184, 90, 30, 110], [1, 2, 3, 4])
    key_to_label, cycles = core.build_catalog(n, CAPS["rule54"]["catalog_order_max"])
    orders = []
    for order in range(2, CAPS["rule54"]["catalog_order_max"] + 1):
        label = "A%d" % order
        cyc, start = cycles[label]
        sig = core.cycle_signature(cyc, start, n)
        rec = {
            "label": label,
            "order": order,
            "start_t": start,
            "period": sig["period"],
            "nclasses": sig["nclasses"],
            "component_counts": sig["component_counts"],
            "defect_counts": sig["defect_counts"],
            "cycle_rows_sha256": core.rows_sha256(cyc, n),
            "cycle_key_sha256": core.cycle_key_sha256(core.cycle_key(cyc, n), n),
        }
        orders.append(rec)
    prior_cmp = {"checked": 0, "matched": [], "mismatched": [], "A4_match": False}
    our_by_order = {o["order"]: o for o in orders}
    for po in prior_extracted.get("prior_orders", []):
        order = po.get("order")
        prior_cmp["checked"] += 1
        if order in our_by_order and (
            our_by_order[order]["cycle_rows_sha256"] == po["cycle_rows_sha256"]
            and our_by_order[order]["cycle_key_sha256"] == po["cycle_key_sha256"]
        ):
            prior_cmp["matched"].append(order)
        else:
            prior_cmp["mismatched"].append(order)
    prior_cmp["A4_match"] = bool(
        key_to_label
        and our_by_order[4]["cycle_rows_sha256"]
        == prior_extracted.get("A4_cycle_rows_sha256")
        and our_by_order[4]["cycle_key_sha256"]
        == prior_extracted.get("A4_cycle_key_sha256")
    )
    inj = core.verify_resource_injection(n, cycles)
    return {
        "background": bg,
        "stepper_verification": stepper,
        "catalog": {
            "ring_n": n,
            "orders": orders,
            "named_class_count": len(key_to_label),
            "expected_named_class_count": len(orders) + 3,
            "all_orders_distinct": len({o["cycle_key_sha256"] for o in orders}) == len(orders),
            "prior_round14_comparison": prior_cmp,
        },
        "resource_injection_verification": inj,
        "_key_to_label": key_to_label,
        "_cycles": cycles,
    }


def _rule54_unconditioned_uptake(cycles, key_to_label) -> Dict[str, Any]:
    n = CAPS["rule54"]["primary_ring_n"]
    step = core.make_stepper(54, n)
    cap = CAPS["rule54"]["cycle_detection_cap"]
    cache: Dict[int, int] = {}
    totals = {
        "checks": 0,
        "success_to_next_order": 0,
        "refusal_same_order": 0,
        "failures": [],
        "outcome_labels": {},
    }
    rows = []
    for order in CAPS["rule54"]["growth_orders_phase_all"]:
        label = "A%d" % order
        next_label = "A%d" % (order + 1)
        cyc, start = cycles[label]
        phase_rows = []
        for phase in range(4):
            x = cyc[phase % len(cyc)]
            t = start + phase
            phase_rec = {"phase": phase, "species": {}}
            for sp in ("M", "P"):
                anchors = core.safe_anchors(x, n, t, sp, core.SAFE_MARGIN)
                succ = 0
                outs: Dict[str, int] = {}
                for m in anchors:
                    y = core.inject(x, n, t, sp, m)
                    lab, _ = core.classify_state(step, y, n, key_to_label, cap=cap, cache=cache)
                    totals["checks"] += 1
                    outs[lab] = outs.get(lab, 0) + 1
                    totals["outcome_labels"][lab] = totals["outcome_labels"].get(lab, 0) + 1
                    if lab == next_label:
                        succ += 1
                        totals["success_to_next_order"] += 1
                    else:
                        if lab == label:
                            totals["refusal_same_order"] += 1
                        totals["failures"].append([order, phase, sp, m, lab])
                phase_rec["species"][sp] = {
                    "n_anchors": len(anchors),
                    "success_to_next_order": succ,
                    "all_succeed": bool(anchors and succ == len(anchors)),
                    "outcomes": outs,
                }
            phase_rows.append(phase_rec)
        rows.append({"order": order, "next_order": order + 1, "phases": phase_rows})
    return {
        "ring_n": n,
        "orders": CAPS["rule54"]["growth_orders_phase_all"],
        "phases": [0, 1, 2, 3],
        "rows": rows,
        "totals": totals,
    }


def _rule54_fixed_channel_supply(cycles, key_to_label) -> Dict[str, Any]:
    n = CAPS["rule54"]["primary_ring_n"]
    step = core.make_stepper(54, n)
    cap = CAPS["rule54"]["fixed_channel_cycle_cap"]
    rounds = CAPS["rule54"]["fixed_channel_rounds"]
    sites = CAPS["rule54"]["fixed_channel_lab_sites"]
    out = {}
    for sp in ("M", "P"):
        c = sites[sp]
        base = 1 if sp == "M" else 2
        cyc, start = cycles["A4"]
        x = cyc[0]
        t = start
        history = []
        for r in range(rounds):
            # Wait until the fixed lab cell pair (c,c+1) is a valid free
            # resource pair for species sp at absolute time t.
            wait = 0
            while True:
                if sp == "M":
                    ok = (c - 1 + t) % 4 == 0
                else:
                    ok = (c - 2 - t) % 4 == 0
                if ok:
                    break
                x = step(x)
                t += 1
                wait += 1
                if wait > 4:
                    raise RuntimeError("channel alignment wait exceeded 4")
            if sp == "M":
                val = (c - 1 + t) % n
            else:
                val = (c - 2 - t) % n
            if val % 4 != 0:
                raise RuntimeError("channel residue not divisible by 4")
            m = (val // 4) % (n // 4)
            if core.inject_cells(n, t, sp, m) != (c, (c + 1) % n):
                raise RuntimeError("channel injection cell mismatch")
            y = core.inject(x, n, t, sp, m)
            label, sig = core.classify_state(step, y, n, key_to_label, cap=cap)
            history.append({
                "round": r,
                "wait_steps": wait,
                "absolute_time": t,
                "anchor_m": m,
                "outcome_label": label,
                "outcome_component_counts": sig.get("component_counts"),
                "outcome_defect_counts": sig.get("defect_counts"),
            })
            # Continue from the canonical cycle representative.  The cycle
            # rows are obtained directly so the absolute time phase is exact.
            cyc2, rel_start, per2 = core.cycle_of(step, y, cap)
            if cyc2 is None:
                break
            x = cyc2[0]
            t = t + rel_start
        labels = [h["outcome_label"] for h in history]
        order_seq = [
            int(lab[1:]) for lab in labels if lab.startswith("A") and lab[1:].isdigit()
        ]
        out[sp] = {
            "lab_site_cells": [c, (c + 1) % n],
            "rounds_requested": rounds,
            "history": history,
            "outcome_labels": labels,
            "order_sequence": order_seq,
            "strictly_increasing_order": bool(
                len(order_seq) == len(labels)
                and all(b > a for a, b in zip(order_seq, order_seq[1:]))
            ),
            "refusal_or_same_order_events": sum(
                1 for a, b in zip(order_seq, order_seq[1:]) if b <= a
            ),
        }
    return out


def _rule54_component_damage(cycles, key_to_label) -> Dict[str, Any]:
    n = CAPS["rule54"]["primary_ring_n"]
    step = core.make_stepper(54, n)
    cap = CAPS["rule54"]["component_damage_cycle_cap"]
    cache: Dict[int, int] = {}
    order = CAPS["rule54"]["component_damage_order"]
    cyc, start = cycles["A%d" % order]
    phase_rows = []
    phase0_totals = {
        "checks": 0,
        "success_to_target": 0,
        "refusals_same": 0,
        "failures": [],
    }
    for phase in CAPS["rule54"]["component_damage_phases"]:
        x = cyc[phase % len(cyc)]
        t = start + phase
        comps = core.defect_components(x, n, t)
        rows = []
        for ci, comp in enumerate(comps):
            y = x
            for c in comp:
                y ^= 1 << c
            lab_alone, sig_alone = core.classify_state(step, y, n, key_to_label, cap=cap, cache=cache)
            rec_sp = {}
            for sp in ("M", "P"):
                anchors = core.safe_anchors(y, n, t, sp, core.SAFE_MARGIN)
                succ = 0
                outs: Dict[str, int] = {}
                for m in anchors:
                    yy = core.inject(y, n, t, sp, m)
                    lab, _ = core.classify_state(step, yy, n, key_to_label, cap=cap, cache=cache)
                    outs[lab] = outs.get(lab, 0) + 1
                    if phase == 0:
                        phase0_totals["checks"] += 1
                        if lab == "A%d" % order:
                            phase0_totals["success_to_target"] += 1
                            succ += 1
                        else:
                            phase0_totals["failures"].append([phase, ci, sp, m, lab])
                    if lab == "A%d" % order:
                        if phase != 0:
                            succ += 1
                rec_sp[sp] = {
                    "n_safe_anchors": len(anchors),
                    "success_to_target": succ,
                    "outcomes": outs,
                }
            rows.append({
                "component_index": ci,
                "component_cells": comp,
                "alone_outcome": lab_alone,
                "alone_period": sig_alone.get("period"),
                "alone_component_counts": sig_alone.get("component_counts"),
                "alone_defect_counts": sig_alone.get("defect_counts"),
                "resources": rec_sp,
            })
        phase_rows.append({"phase": phase, "rows": rows})
    # Domain-interior single-cell flips at A4 phase 0 (cells 1,3,5,7 are
    # background cells inside the 8-cell support of the A4 domain).
    x0 = cyc[0]
    t0 = start
    interior = []
    interior_totals = {"alone": 0, "repaired_to_target": 0, "resource_trials": 0}
    for cell in CAPS["rule54"]["interior_flip_cells_A4_phase0"]:
        y = x0 ^ (1 << cell)
        lab, sig = core.classify_state(step, y, n, key_to_label, cap=cap, cache=cache)
        rec = {
            "cell": cell,
            "alone_outcome": lab,
            "alone_period": sig.get("period"),
            "alone_component_counts": sig.get("component_counts"),
            "alone_defect_counts": sig.get("defect_counts"),
            "resources": {},
        }
        interior_totals["alone"] += 1
        for sp in ("M", "P"):
            anchors = core.safe_anchors(y, n, t0, sp, core.SAFE_MARGIN)
            succ = 0
            outs: Dict[str, int] = {}
            for m in anchors:
                yy = core.inject(y, n, t0, sp, m)
                lab2, _ = core.classify_state(step, yy, n, key_to_label, cap=cap, cache=cache)
                outs[lab2] = outs.get(lab2, 0) + 1
                interior_totals["resource_trials"] += 1
                if lab2 == "A4":
                    succ += 1
                    interior_totals["repaired_to_target"] += 1
            rec["resources"][sp] = {
                "n_safe_anchors": len(anchors),
                "success_to_target": succ,
                "outcomes": outs,
            }
        interior.append(rec)
    return {
        "order": order,
        "phases": phase_rows,
        "phase0_totals": phase0_totals,
        "interior_flips": interior,
        "interior_flip_totals": interior_totals,
        "interior_flip_cells": CAPS["rule54"]["interior_flip_cells_A4_phase0"],
    }


def _rule54_localized_refusal_scan(cycles, key_to_label) -> Dict[str, Any]:
    n = CAPS["rule54"]["primary_ring_n"]
    step = core.make_stepper(54, n)
    cfg = CAPS["rule54"]["localized_refusal_scan"]
    cap = cfg["injection_cycle_cap"]
    cache: Dict[int, int] = {}
    candidates: Dict[Tuple[int, ...], Dict[str, Any]] = {}

    def span_of(cyc: Sequence[int], start: int) -> int:
        allc = set()
        for idx, xx in enumerate(cyc):
            allc.update(core.defect_cells(xx, n, start + idx))
        if not allc:
            return 0
        cs = sorted(allc)
        gaps = [(cs[(i + 1) % len(cs)] - cs[i]) % n for i in range(len(cs))]
        return n - max(gaps)

    def consider(cyc: Sequence[int], start: int, source: str) -> None:
        if cyc is None:
            return
        if len(cyc) != cfg["max_cycle_period"]:
            return
        key = core.cycle_key(cyc, n)
        if key in candidates:
            return
        span = span_of(cyc, start)
        if not (0 < span <= cfg["span_max"]):
            return
        comps = [len(core.defect_components(xx, n, start + idx)) for idx, xx in enumerate(cyc)]
        defs = [
            sum(len(c) for c in core.defect_components(xx, n, start + idx))
            for idx, xx in enumerate(cyc)
        ]
        candidates[key] = {
            "cycle": list(cyc),
            "start": start,
            "source": source,
            "span": span,
            "max_components": max(comps),
            "max_defects": max(defs),
            "component_counts": comps,
            "defect_counts": defs,
            "label": key_to_label.get(key, "OTHER"),
        }

    # (a) all defect masks in the first seed_window_cells cells of B_0.
    wcells = cfg["seed_window_cells"]
    for mask in range(1 << wcells):
        x = core.bg_row(n, 0)
        for i in range(wcells):
            if (mask >> i) & 1:
                x ^= 1 << i
        cyc, start, per = core.cycle_of(step, x, cfg["seed_cycle_cap"])
        consider(cyc, start, "window_mask=%d" % mask)
    # (b) single-domain seeds (b,k) labels, widths 1..domain_widths max.
    for b, k in cfg["domain_labels"]:
        for w in cfg["domain_widths"]:
            x = core.build_domain_row(n, (b, k), 0, w, (0, 0))
            cyc, start, per = core.cycle_of(step, x, cfg["domain_cycle_cap"])
            consider(cyc, start, "domain_(%d,%d)_w%d" % (b, k, w))

    totals = {
        "candidates": len(candidates),
        "candidates_A_family": sum(1 for c in candidates.values() if c["label"].startswith("A")),
        "candidates_other_localized": sum(
            1 for c in candidates.values() if not c["label"].startswith("A")
        ),
        "safe_injections": 0,
        "REFUSAL_SAME": 0,
        "GROWTH": 0,
        "OTHER_NON_GROWTH": 0,
        "CAP": 0,
    }
    cand_records = []
    for key, rec in sorted(
        candidates.items(), key=lambda kv: core.cycle_key_sha256(kv[0], n)
    ):
        safes = 0
        counts = {"REFUSAL_SAME": 0, "GROWTH": 0, "OTHER_NON_GROWTH": 0, "CAP": 0}
        for phase in range(4):
            cyc = rec["cycle"]
            x = cyc[phase % len(cyc)]
            t = rec["start"] + phase
            for sp in ("M", "P"):
                for m in core.safe_anchors(x, n, t, sp, core.SAFE_MARGIN):
                    safes += 1
                    y = core.inject(x, n, t, sp, m)
                    cy2, st2, p2 = core.cycle_of(step, y, cap)
                    if cy2 is None:
                        counts["CAP"] += 1
                        totals["CAP"] += 1
                        continue
                    k2 = core.cycle_key(cy2, n, cache)
                    if k2 == key:
                        counts["REFUSAL_SAME"] += 1
                        totals["REFUSAL_SAME"] += 1
                        continue
                    comps2 = [
                        len(core.defect_components(xx, n, st2 + idx))
                        for idx, xx in enumerate(cy2)
                    ]
                    defs2 = [
                        sum(len(c) for c in core.defect_components(xx, n, st2 + idx))
                        for idx, xx in enumerate(cy2)
                    ]
                    if max(defs2) > rec["max_defects"] or max(comps2) > rec["max_components"]:
                        counts["GROWTH"] += 1
                        totals["GROWTH"] += 1
                    else:
                        counts["OTHER_NON_GROWTH"] += 1
                        totals["OTHER_NON_GROWTH"] += 1
        totals["safe_injections"] += safes
        cand_records.append({
            "cycle_key_sha256": core.cycle_key_sha256(key, n),
            "label": rec["label"],
            "source": rec["source"],
            "span": rec["span"],
            "max_components": rec["max_components"],
            "max_defects": rec["max_defects"],
            "component_counts": rec["component_counts"],
            "defect_counts": rec["defect_counts"],
            "safe_injections": safes,
            "outcomes": counts,
        })
    return {
        "declared_seed_space": {
            "ring_n": n,
            "seed_window_cells": cfg["seed_window_cells"],
            "window_masks": 1 << cfg["seed_window_cells"],
            "domain_labels": cfg["domain_labels"],
            "domain_widths": cfg["domain_widths"],
            "max_cycle_period": cfg["max_cycle_period"],
            "span_max": cfg["span_max"],
            "injection_cycle_cap": cap,
        },
        "totals": totals,
        "candidates": cand_records,
    }


def _rule54_negative_controls() -> Dict[str, Any]:
    widths = CAPS["rule54"]["negative_control_widths"]
    out: Dict[str, Any] = {}
    # Rule 0 collapses every state to 0.
    checks = 0
    failures = []
    for n in widths:
        step = core.make_stepper(0, n)
        for x in range(1 << n):
            checks += 1
            if step(x) != 0:
                failures.append([n, x])
    out["rule0_all_zero_collapse"] = {"checks": checks, "failures": failures}
    # Rule 255 collapses every state to all ones.
    checks = 0
    failures = []
    for n in widths:
        step = core.make_stepper(255, n)
        mask = (1 << n) - 1
        for x in range(1 << n):
            checks += 1
            if step(x) != mask:
                failures.append([n, x])
    out["rule255_all_ones_collapse"] = {"checks": checks, "failures": failures}
    # Rule 204 is the identity.
    checks = 0
    failures = []
    for n in widths:
        step = core.make_stepper(204, n)
        for x in range(1 << n):
            checks += 1
            if step(x) != x:
                failures.append([n, x])
    out["rule204_identity"] = {"checks": checks, "failures": failures}
    # Rule 184 conserves the number of 1s exactly.
    checks = 0
    failures = []
    for n in widths:
        step = core.make_stepper(184, n)
        for x in range(1 << n):
            checks += 1
            if bin(step(x)).count("1") != bin(x).count("1"):
                failures.append([n, x])
    out["rule184_particle_number_conservation"] = {
        "checks": checks,
        "failures": failures,
        "obstruction_note": (
            "conserved 1-count bars annihilation/refusal of excess resource "
            "particles without destroying structure cells; no thermostat-like "
            "uptake/refusal can lower resource count while preserving structure "
            "under this invariant"
        ),
    }
    return out


# ---------------------------------------------------------------------------
# Declared 4-state radius-3 construct: witnesses and diagnostics
# ---------------------------------------------------------------------------


def _construct_primitive_checks() -> Dict[str, Any]:
    rings = CAPS["construct"]["ring_scaling"]
    primary_n = CAPS["construct"]["primary_ring_n"]
    table = core.construct_rule_table()
    checks = {"all_zero_fixed": 0, "target_stable_rings": 0, "translation_covariance": 0}
    failures: List[Any] = []
    # All-zero background is a fixed point for every ring used.
    for n in rings:
        checks["all_zero_fixed"] += 1
        if core.construct_step(0, n) != 0:
            failures.append(["all_zero", n])
    # Target state stable for T=20 on every ring.
    target_words = {}
    for n in rings:
        tgt, b0 = core.construct_target_state(n)
        rows = core.construct_simulate(core.construct_step, tgt, n, 20)
        checks["target_stable_rings"] += 1
        if not all(core.construct_is_target(y, n) for y in rows):
            failures.append(["target_stable", n])
        target_words[str(n)] = core.construct_word(tgt, n)
    # Free resource ballistic motion in all-zero background.
    free_checks = 0
    free_failures = []
    for site in range(primary_n):
        for sp, state, vel in (("M", core.C_M, -1), ("P", core.C_P, 1)):
            x = state << (2 * site)
            xc = x
            for t in range(12):
                got = [i for i in range(primary_n) if core.construct_get(xc, i, primary_n) == state]
                want = [(site + vel * t) % primary_n]
                free_checks += 1
                if got != want:
                    free_failures.append([site, sp, t, got, want])
                xc = core.construct_step(xc, primary_n)
    # Translation covariance: step(shift_k(x)) == shift_k(step(x)).
    trans_checks = 0
    trans_failures = []
    n = primary_n
    tgt, b0 = core.construct_target_state(n)
    samples = [
        tgt,
        core.construct_set(tgt, b0, core.C_BG, n),
        _construct_inject(tgt, n, (b0 - 6) % n, core.C_P),
        _construct_inject(tgt, n, (b0 + 5) % n, core.C_M),
        core.construct_from_word("P.M.SSS.SS..M.P" + "." * (n - 16), n),
    ]
    for x in samples:
        for k in range(0, n, 5):
            sx = _construct_shift(x, n, k)
            lhs = _construct_shift(core.construct_step(x, n), n, k)
            rhs = core.construct_step(sx, n)
            trans_checks += 1
            if lhs != rhs:
                trans_failures.append([k])
    checks["translation_covariance"] = trans_checks
    return {
        "rule_table": table,
        "background": {
            "state": core.C_BG,
            "spatial_period_p": 1,
            "temporal_period_L": 1,
            "pure_shift_s": 0,
            "signed_s": 0,
            "phase_group": "trivial (single all-zero background)" ,
        },
        "target_words": target_words,
        "free_particle_motion": {"checks": free_checks, "failures": free_failures},
        "translation_covariance": {"checks": trans_checks, "failures": trans_failures},
        "checks": checks,
        "failures": failures,
    }


def _construct_property1(primary_n: int) -> Dict[str, Any]:
    tgt, b0 = core.construct_target_state(primary_n)
    p_site = (b0 + CAPS["construct"]["P_injection_offset"]) % primary_n
    m_site = (b0 + CAPS["construct"]["M_injection_offset"]) % primary_n
    T = CAPS["construct"]["injection_horizon"]
    states = {
        "intact_setpoint": tgt,
        "boundary_left_deleted": core.construct_set(tgt, b0, core.C_BG, primary_n),
        "boundary_right_deleted": core.construct_set(tgt, b0 + 2, core.C_BG, primary_n),
        "interior_middle_deleted": core.construct_set(tgt, b0 + 1, core.C_BG, primary_n),
        "overgrown_left": core.construct_set(tgt, (b0 - 1) % primary_n, core.C_S, primary_n),
        "overgrown_right": core.construct_set(tgt, b0 + 3, core.C_S, primary_n),
        "isolated_fragment": sum(
            core.C_S << (2 * ((b0 + i) % primary_n)) if i == 0 else 0
            for i in range(primary_n)
        ),
    }
    actions = {
        "no_supply": None,
        "inject_P_at_fixed_site": (p_site, core.C_P),
        "inject_M_at_fixed_site": (m_site, core.C_M),
    }
    rows = []
    outcome_counts: Dict[str, int] = {}
    for state_name, init in states.items():
        for action_name, act in actions.items():
            x = init
            injection = None
            if act is not None:
                site, kind = act
                if core.construct_get(x, site, primary_n) == core.C_BG:
                    x = _construct_inject(x, primary_n, site, kind)
                    injection = {"site": site, "kind": "P" if kind == core.C_P else "M"}
                else:
                    injection = {"site": site, "kind": "blocked_not_background"}
            rows_traj = core.construct_simulate(core.construct_step, x, primary_n, T)
            summ = _construct_trajectory_summary(rows_traj, primary_n)
            init_org = core.construct_organization_intact(init, primary_n)
            init_max = core.construct_max_run(init, primary_n)
            if summ["final_target_class"]:
                if init_max > 3:
                    outcome = "SHED_TO_SETPOINT"
                elif init_org:
                    outcome = "REFUSAL_OR_STABLE_AT_SETPOINT"
                else:
                    outcome = "RESTORED_TO_SETPOINT"
            elif summ["final_organization_intact"]:
                outcome = "INTACT_STRUCTURE_WITH_ENV_RESOURCES"
            else:
                outcome = "NOT_RESTORED"
            outcome_counts[outcome] = outcome_counts.get(outcome, 0) + 1
            rec = {
                "internal_state": state_name,
                "external_action": action_name,
                "injection": injection,
                "initial": _construct_run_signature(init, primary_n),
                **summ,
                "outcome": outcome,
            }
            # Preserve full trajectory words for the core same-action witnesses.
            if action_name == "inject_P_at_fixed_site" and state_name in (
                "intact_setpoint",
                "boundary_left_deleted",
                "interior_middle_deleted",
                "overgrown_left",
            ):
                rec["trajectory_words"] = [core.construct_word(y, primary_n) for y in rows_traj]
            rows.append(rec)
    # Explicit same-external-action comparison summary.
    def _find(state_name: str, action_name: str) -> Dict[str, Any]:
        for r in rows:
            if r["internal_state"] == state_name and r["external_action"] == action_name:
                return r
        raise KeyError((state_name, action_name))

    intact_p = _find("intact_setpoint", "inject_P_at_fixed_site")
    damaged_p = _find("boundary_left_deleted", "inject_P_at_fixed_site")
    summary = {
        "fixed_external_action": {
            "site": p_site,
            "species": "P",
            "initial_time": 0,
            "horizon": T,
        },
        "intact_outcome": {
            "final_target_class": intact_p["final_target_class"],
            "max_s_run": intact_p["max_s_run_over_trajectory"],
            "resource_consumed": intact_p["final_resource_count"] == 0,
            "outcome": intact_p["outcome"],
        },
        "boundary_damaged_outcome": {
            "final_target_class": damaged_p["final_target_class"],
            "s_count_change": [
                damaged_p["initial_s_count"],
                damaged_p["final_s_count"],
            ],
            "resource_consumed": damaged_p["final_resource_count"] == 0,
            "outcome": damaged_p["outcome"],
        },
        "internal_state_conditioned": bool(
            intact_p["outcome"] == "REFUSAL_OR_STABLE_AT_SETPOINT"
            and damaged_p["outcome"] == "RESTORED_TO_SETPOINT"
            and damaged_p["final_s_count"] > damaged_p["initial_s_count"]
            and intact_p["final_s_count"] == intact_p["initial_s_count"]
        ),
        "outcome_counts": outcome_counts,
    }
    return {
        "ring_n": primary_n,
        "block_start": b0,
        "P_site": p_site,
        "M_site": m_site,
        "state_action_table": rows,
        "summary": summary,
    }


def _construct_property2(primary_n: int) -> Dict[str, Any]:
    tgt, b0 = core.construct_target_state(primary_n)
    p_site = (b0 + CAPS["construct"]["P_injection_offset"]) % primary_n
    m_site = (b0 + CAPS["construct"]["M_injection_offset"]) % primary_n
    T = CAPS["construct"]["injection_horizon"]
    damage_defs = {
        "boundary_left_delete": core.construct_set(tgt, b0, core.C_BG, primary_n),
        "boundary_right_delete": core.construct_set(tgt, b0 + 2, core.C_BG, primary_n),
        "interior_middle_delete": core.construct_set(tgt, b0 + 1, core.C_BG, primary_n),
        "overgrowth_left_add": core.construct_set(tgt, (b0 - 1) % primary_n, core.C_S, primary_n),
        "overgrowth_right_add": core.construct_set(tgt, b0 + 3, core.C_S, primary_n),
        "stray_S_far": core.construct_set(tgt, (b0 + 8) % primary_n, core.C_S, primary_n),
        "double_delete_adjacent": core.construct_set(
            core.construct_set(tgt, b0, core.C_BG, primary_n),
            b0 + 1,
            core.C_BG,
            primary_n,
        ),
    }
    rows = []
    for dmg_name, init in damage_defs.items():
        for supply_mode, act in (
            ("none", None),
            ("ambient_P", (p_site, core.C_P)),
            ("ambient_M", (m_site, core.C_M)),
        ):
            x = init
            if act is not None:
                site, kind = act
                if core.construct_get(x, site, primary_n) == core.C_BG:
                    x = _construct_inject(x, primary_n, site, kind)
            traj = core.construct_simulate(core.construct_step, x, primary_n, T)
            summ = _construct_trajectory_summary(traj, primary_n)
            init_org = core.construct_organization_intact(init, primary_n)
            init_runs = core.construct_structure_runs(init, primary_n)
            steps_org = summ["steps_to_organization_intact"]
            if summ["final_target_class"] and not init_org:
                if max(summ["max_s_run_over_trajectory"], core.construct_max_run(init, primary_n)) > 3:
                    outcome = "SHED_TO_SETPOINT"
                elif steps_org == 1:
                    outcome = "AUTONOMOUS_1STEP_RESTORED"
                elif steps_org is not None:
                    outcome = "RESOURCE_ASSISTED_RESTORED"
                else:
                    outcome = "NOT_RESTORED"
            elif summ["final_target_class"]:
                outcome = "ALREADY_OR_RETAINED_TARGET"
            elif summ["final_organization_intact"]:
                outcome = "INTACT_WITH_RESOURCES"
            else:
                outcome = "NOT_RESTORED"
            rec_row = {
                "damage": dmg_name,
                "supply_mode": supply_mode,
                "initial_organization_intact": init_org,
                "initial_runs": [len(r) for r in init_runs],
                **summ,
                "outcome": outcome,
            }
            if (
                dmg_name in ("interior_middle_delete", "boundary_left_delete", "double_delete_adjacent")
                and supply_mode in ("none", "ambient_P")
            ):
                rec_row["trajectory_words"] = [
                    core.construct_word(y, primary_n) for y in traj
                ]
            rows.append(rec_row)
    # Translation aggregate: all block starts and each of the three cells
    # deleted, with none/P/M supply, verify explicit counts.
    trans_counts = {
        "none_interior_restored": 0,
        "none_interior_total": 0,
        "P_boundary_restored": 0,
        "P_boundary_total": 0,
        "M_boundary_restored": 0,
        "M_boundary_total": 0,
    }
    trans_failures = []
    for start in range(primary_n):
        tgt_s, _ = core.construct_target_state(primary_n, start)
        for cell_offset in range(3):
            pos = (start + cell_offset) % primary_n
            damaged = core.construct_set(tgt_s, pos, core.C_BG, primary_n)
            # none
            traj = core.construct_simulate(core.construct_step, damaged, primary_n, 12)
            if cell_offset == 1:
                trans_counts["none_interior_total"] += 1
                if core.construct_is_target(traj[-1], primary_n):
                    trans_counts["none_interior_restored"] += 1
                else:
                    trans_failures.append(["none_interior", start])
            # P supply from relative P site
            ps = (start + CAPS["construct"]["P_injection_offset"]) % primary_n
            if core.construct_get(damaged, ps, primary_n) == core.C_BG:
                y = _construct_inject(damaged, primary_n, ps, core.C_P)
                traj_p = core.construct_simulate(core.construct_step, y, primary_n, 15)
                if cell_offset in (0, 2):
                    trans_counts["P_boundary_total"] += 1
                    if core.construct_is_target(traj_p[-1], primary_n):
                        trans_counts["P_boundary_restored"] += 1
                    else:
                        trans_failures.append(["P_boundary", start, cell_offset])
            # M supply from relative M site
            ms = (start + CAPS["construct"]["M_injection_offset"]) % primary_n
            if core.construct_get(damaged, ms, primary_n) == core.C_BG:
                y = _construct_inject(damaged, primary_n, ms, core.C_M)
                traj_m = core.construct_simulate(core.construct_step, y, primary_n, 15)
                if cell_offset in (0, 2):
                    trans_counts["M_boundary_total"] += 1
                    if core.construct_is_target(traj_m[-1], primary_n):
                        trans_counts["M_boundary_restored"] += 1
                    else:
                        trans_failures.append(["M_boundary", start, cell_offset])
    return {
        "ring_n": primary_n,
        "block_start": b0,
        "damage_supply_table": rows,
        "translation_aggregate": trans_counts,
        "translation_failures": trans_failures,
        "bounded_obstruction": {
            "double_delete_adjacent": "single isolated S dies; not restored by one ambient resource within horizon",
            "observed_outcomes": [
                r["outcome"]
                for r in rows
                if r["damage"] == "double_delete_adjacent"
            ],
        },
    }


def _construct_property3(primary_n: int) -> Dict[str, Any]:
    rings = CAPS["construct"]["ring_scaling"]
    tgt, b0 = core.construct_target_state(primary_n)
    batch_records = []
    failures = []
    for sp, state in (("P", core.C_P), ("M", core.C_M)):
        for k in CAPS["construct"]["excess_batch_k"]:
            sites = _construct_sites(primary_n, b0, sp, k)
            if len(set(sites)) != k or any(core.construct_get(tgt, s, primary_n) != core.C_BG for s in sites):
                failures.append(["site_invalid", sp, k, sites])
                continue
            x = tgt
            for s in sites:
                x = _construct_inject(x, primary_n, s, state)
            T = 2 * primary_n + 30
            traj = core.construct_simulate(core.construct_step, x, primary_n, T)
            summ = _construct_trajectory_summary(traj, primary_n)
            ok = (
                summ["final_target_class"]
                and summ["max_s_run_over_trajectory"] == 3
                and summ["final_resource_count"] == 0
            )
            if not ok:
                failures.append([sp, k, summ])
            rec_batch = {
                "species": sp,
                "k": k,
                "sites": sites,
                "horizon": T,
                **summ,
                "overgrowth_resisted": ok,
            }
            if sp == "P" and k == 4:
                rec_batch["trajectory_words"] = [
                    core.construct_word(y, primary_n) for y in traj
                ]
            batch_records.append(rec_batch)
    # Mixed M/P batch (k=3 each).
    k = CAPS["construct"]["mixed_batch_k"]
    p_sites = _construct_sites(primary_n, b0, "P", k)
    m_sites = _construct_sites(primary_n, b0, "M", k)
    mixed_ok = len(set(p_sites) & set(m_sites)) == 0 and all(
        core.construct_get(tgt, s, primary_n) == core.C_BG for s in p_sites + m_sites
    )
    x = tgt
    if mixed_ok:
        for s in p_sites:
            x = _construct_inject(x, primary_n, s, core.C_P)
        for s in m_sites:
            x = _construct_inject(x, primary_n, s, core.C_M)
        traj = core.construct_simulate(core.construct_step, x, primary_n, 2 * primary_n + 30)
        mixed_summ = _construct_trajectory_summary(traj, primary_n)
        mixed_result = {
            "P_sites": p_sites,
            "M_sites": m_sites,
            "horizon": 2 * primary_n + 30,
            **mixed_summ,
            "overgrowth_resisted": bool(
                mixed_summ["final_target_class"]
                and mixed_summ["max_s_run_over_trajectory"] == 3
                and mixed_summ["final_resource_count"] == 0
            ),
        }
    else:
        mixed_result = {"overgrowth_resisted": False, "error": "overlapping sites"}
        failures.append(["mixed_sites", p_sites, m_sites])
    # Continuous channel excess supply: inject deterministically into empty
    # background channels for T steps while the CA evolves.
    T_cont = CAPS["construct"]["continuous_excess_T"]
    channels = [
        (b0 - 4) % primary_n,
        (b0 - 6) % primary_n,
        (b0 + 5) % primary_n,
        (b0 + 7) % primary_n,
    ]
    x = tgt
    injections = 0
    max_run = 0
    for t in range(T_cont):
        site = channels[t % len(channels)]
        kind = core.C_P if (t % 2 == 0) else core.C_M
        if core.construct_get(x, site, primary_n) == core.C_BG:
            x = core.construct_set(x, site, kind, primary_n)
            injections += 1
        max_run = max(max_run, core.construct_max_run(x, primary_n))
        x = core.construct_step(x, primary_n)
    continuous_result = {
        "horizon": T_cont,
        "channels": channels,
        "injections": injections,
        "max_s_run_over_trajectory": max_run,
        "final_organization_intact": core.construct_organization_intact(x, primary_n),
        "final_resource_count": len(core.construct_resource_cells(x, primary_n)),
        "final_word": core.construct_word(x, primary_n),
        "overgrowth_resisted": bool(
            core.construct_organization_intact(x, primary_n) and max_run == 3
        ),
    }
    # Overgrowth shedding from explicit block lengths 4..8 without supply.
    shedding = []
    for length in range(4, 9):
        x = 0
        for j in range(length):
            x |= core.C_S << (2 * ((b0 + j) % primary_n))
        traj = core.construct_simulate(core.construct_step, x, primary_n, 12)
        summ = _construct_trajectory_summary(traj, primary_n)
        rec = {
            "initial_block_length": length,
            "expected_steps_to_setpoint": length - 3,
            "steps_to_target_class": summ["steps_to_target_class"],
            "final_target_class": summ["final_target_class"],
            "trajectory_sha256": summ["trajectory_sha256"],
            "shed_ok": bool(
                summ["final_target_class"]
                and summ["steps_to_target_class"] == length - 3
            ),
        }
        if length == 4:
            rec["trajectory_words"] = [core.construct_word(y, primary_n) for y in traj]
        shedding.append(rec)
    # Ring-size scaling: excess batch k=4 on every declared ring.
    scaling = []
    for n in rings:
        tgt_n, b0_n = core.construct_target_state(n)
        sites = _construct_sites(n, b0_n, "P", 4)
        if len(set(sites)) != 4 or any(core.construct_get(tgt_n, s, n) != core.C_BG for s in sites):
            scaling.append({"ring_n": n, "ok": False, "error": "sites_invalid"})
            continue
        x = tgt_n
        for s in sites:
            x = _construct_inject(x, n, s, core.C_P)
        traj = core.construct_simulate(core.construct_step, x, n, 2 * n + 30)
        summ = _construct_trajectory_summary(traj, n)
        scaling.append({
            "ring_n": n,
            "target_size": 3,
            "sites": sites,
            "final_target_class": summ["final_target_class"],
            "max_s_run_over_trajectory": summ["max_s_run_over_trajectory"],
            "final_resource_count": summ["final_resource_count"],
            "ok": bool(
                summ["final_target_class"]
                and summ["max_s_run_over_trajectory"] == 3
                and summ["final_resource_count"] == 0
            ),
        })
    return {
        "ring_n": primary_n,
        "block_start": b0,
        "batch_records": batch_records,
        "mixed_batch": mixed_result,
        "continuous_channel": continuous_result,
        "overgrowth_shedding": shedding,
        "ring_scaling": scaling,
        "failures": failures,
    }


def _construct_property4(primary_n: int) -> Dict[str, Any]:
    tgt, b0 = core.construct_target_state(primary_n)
    p_site = (b0 + CAPS["construct"]["P_injection_offset"]) % primary_n
    m_site = (b0 + CAPS["construct"]["M_injection_offset"]) % primary_n
    # Combined schedule: periodic mixed resource injections + periodic boundary
    # damage; the organization must remain intact at checkpoints and recover
    # every damage event.
    T1 = CAPS["construct"]["fluctuation_combined_T"]
    x = tgt
    rows = []
    events = {"injections": 0, "damage_events": 0, "recoveries": 0}
    pending_damage = False
    checkpoints = 0
    intact_checkpoints = 0
    max_run = 0
    checkpoint_words = []
    transient_run4_witness = None
    for t in range(T1):
        rows.append(x)
        if t % 20 == 0:
            checkpoints += 1
            checkpoint_words.append(core.construct_word(x, primary_n))
            if core.construct_organization_intact(x, primary_n):
                intact_checkpoints += 1
        if t > 0 and t % 37 == 0 and core.construct_organization_intact(x, primary_n):
            runs = core.construct_structure_runs(x, primary_n)
            pos = runs[0][0] if ((t // 37) % 2 == 0) else runs[0][-1]
            x = core.construct_set(x, pos, core.C_BG, primary_n)
            events["damage_events"] += 1
            pending_damage = True
        if t % 5 == 0 and core.construct_get(x, p_site, primary_n) == core.C_BG:
            x = core.construct_set(x, p_site, core.C_P, primary_n)
            events["injections"] += 1
        if t % 7 == 0 and core.construct_get(x, m_site, primary_n) == core.C_BG:
            x = core.construct_set(x, m_site, core.C_M, primary_n)
            events["injections"] += 1
        if pending_damage and core.construct_organization_intact(x, primary_n):
            events["recoveries"] += 1
            pending_damage = False
        current_run = core.construct_max_run(x, primary_n)
        if current_run > 3 and transient_run4_witness is None:
            next_row = core.construct_step(x, primary_n)
            transient_run4_witness = {
                "step": t,
                "row_word": core.construct_word(x, primary_n),
                "next_row_word": core.construct_word(next_row, primary_n),
                "row_max_s_run": current_run,
                "next_row_max_s_run": core.construct_max_run(next_row, primary_n),
            }
        max_run = max(max_run, current_run)
        x = core.construct_step(x, primary_n)
    rows.append(x)
    if pending_damage and core.construct_organization_intact(x, primary_n):
        events["recoveries"] += 1
        pending_damage = False
    # count checkpoints on row list including final? we recorded every t%20==0
    combined = {
        "horizon": T1,
        "checkpoints": checkpoints,
        "intact_checkpoints": intact_checkpoints,
        "events": events,
        "max_s_run_over_trajectory": max_run,
        "final_organization_intact": core.construct_organization_intact(x, primary_n),
        "final_resource_count": len(core.construct_resource_cells(x, primary_n)),
        "trajectory_sha256": core.construct_rows_sha256(rows, primary_n),
        "checkpoint_words": checkpoint_words,
        "transient_run4_witness": transient_run4_witness,
        "persistence_ok": bool(
            checkpoints == intact_checkpoints
            and events["recoveries"] == events["damage_events"]
            and core.construct_organization_intact(x, primary_n)
            and max_run <= 4
        ),
        "bounded_transient_note": (
            "simultaneous opposite-species attachment to a damaged length-2 "
            "block can transiently create length 4; one CA step sheds back to 3"
        ),
    }
    # Alternating schedule without damage.
    T2 = CAPS["construct"]["alternating_schedule_T"]
    x = tgt
    rows2 = []
    cps = 0
    intact_cps = 0
    max_run2 = 0
    inj2 = 0
    checkpoint_words2 = []
    for t in range(T2):
        rows2.append(x)
        if t % 20 == 0:
            cps += 1
            checkpoint_words2.append(core.construct_word(x, primary_n))
            if core.construct_organization_intact(x, primary_n):
                intact_cps += 1
        if t % 3 == 0 and core.construct_get(x, p_site, primary_n) == core.C_BG:
            x = core.construct_set(x, p_site, core.C_P, primary_n)
            inj2 += 1
        if t % 4 == 1 and core.construct_get(x, m_site, primary_n) == core.C_BG:
            x = core.construct_set(x, m_site, core.C_M, primary_n)
            inj2 += 1
        max_run2 = max(max_run2, core.construct_max_run(x, primary_n))
        x = core.construct_step(x, primary_n)
    rows2.append(x)
    alternating = {
        "horizon": T2,
        "checkpoints": cps,
        "intact_checkpoints": intact_cps,
        "injections": inj2,
        "max_s_run_over_trajectory": max_run2,
        "final_organization_intact": core.construct_organization_intact(x, primary_n),
        "final_resource_count": len(core.construct_resource_cells(x, primary_n)),
        "trajectory_sha256": core.construct_rows_sha256(rows2, primary_n),
        "checkpoint_words": checkpoint_words2,
        "persistence_ok": bool(
            cps == intact_cps
            and core.construct_organization_intact(x, primary_n)
            and max_run2 == 3
        ),
    }
    # Repeated boundary damage + ambient resource repair rounds.
    rounds_n = CAPS["construct"]["repair_rounds"]
    H = CAPS["construct"]["repair_horizon"]
    x = tgt
    round_records = []
    total_steps = 0
    total_cell_steps = 0
    rows3 = [x]
    ok_rounds = 0
    for r in range(rounds_n):
        if not core.construct_is_target(x, primary_n):
            round_records.append({"round": r, "ok": False, "start_target": False})
            break
        runs = core.construct_structure_runs(x, primary_n)
        pos = runs[0][0] if r % 2 == 0 else runs[0][-1]
        x = core.construct_set(x, pos, core.C_BG, primary_n)
        if core.construct_get(x, p_site, primary_n) == core.C_BG:
            x = core.construct_set(x, p_site, core.C_P, primary_n)
        steps = 0
        while not core.construct_is_target(x, primary_n) and steps < H:
            x = core.construct_step(x, primary_n)
            rows3.append(x)
            steps += 1
        ok = core.construct_is_target(x, primary_n)
        if ok:
            ok_rounds += 1
        total_steps += steps
        total_cell_steps += steps * primary_n
        round_records.append({
            "round": r,
            "damage_pos": pos,
            "recovery_steps": steps,
            "target_reached": ok,
        })
    periodic_repair = {
        "rounds": rounds_n,
        "ok_rounds": ok_rounds,
        "recovery_steps": [r["recovery_steps"] for r in round_records if "recovery_steps" in r],
        "total_steps": total_steps,
        "total_cell_steps": total_cell_steps,
        "final_target_class": core.construct_is_target(x, primary_n),
        "trajectory_sha256": core.construct_rows_sha256(rows3, primary_n),
        "persistence_ok": bool(ok_rounds == rounds_n and core.construct_is_target(x, primary_n)),
    }
    # Gauge/ring persistence: organization intact under every declared ring.
    ring_checks = []
    for n in CAPS["construct"]["ring_scaling"]:
        tgt_n, b0_n = core.construct_target_state(n)
        p_site_n = (b0_n + CAPS["construct"]["P_injection_offset"]) % n
        x = tgt_n
        for t in range(40):
            if t % 5 == 0 and core.construct_get(x, p_site_n, n) == core.C_BG:
                x = core.construct_set(x, p_site_n, core.C_P, n)
            x = core.construct_step(x, n)
        ring_checks.append({
            "ring_n": n,
            "final_organization_intact": core.construct_organization_intact(x, n),
            "final_resource_count": len(core.construct_resource_cells(x, n)),
        })
    return {
        "ring_n": primary_n,
        "block_start": b0,
        "combined_supply_and_damage_schedule": combined,
        "alternating_supply_schedule": alternating,
        "periodic_damage_repair": periodic_repair,
        "ring_scaling_persistence": ring_checks,
        "background_phase": "trivial p=1,s=0,L=1; gauge = ring translation/time origin",
    }


def _construct_intervention_separation(primary_n: int) -> Dict[str, Any]:
    tgt, b0 = core.construct_target_state(primary_n)
    p_site = (b0 + CAPS["construct"]["P_injection_offset"]) % primary_n
    T = 20
    rows = []
    # Define interventions and run exact short trajectories.
    # 1. internal boundary damage, no supply
    x = core.construct_set(tgt, b0, core.C_BG, primary_n)
    traj = core.construct_simulate(core.construct_step, x, primary_n, T)
    rows.append({
        "name": "do_internal_boundary_delete_no_supply",
        "intervention_class": "internal_do",
        "external_writes_after_initial": 0,
        "endogenous_dynamics": True,
        "outcome": "damaged_length2_persists_no_repair_without_resource",
        "final_organization_intact": core.construct_organization_intact(traj[-1], primary_n),
        "final_target": core.construct_is_target(traj[-1], primary_n),
    })
    # 2. internal interior damage, no supply
    x = core.construct_set(tgt, b0 + 1, core.C_BG, primary_n)
    traj = core.construct_simulate(core.construct_step, x, primary_n, T)
    rows.append({
        "name": "do_internal_interior_delete_no_supply",
        "intervention_class": "internal_do",
        "external_writes_after_initial": 0,
        "endogenous_dynamics": True,
        "outcome": "hole_filled_in_1_step",
        "final_organization_intact": core.construct_organization_intact(traj[-1], primary_n),
        "final_target": core.construct_is_target(traj[-1], primary_n),
        "steps_to_target": next(
            (i for i, y in enumerate(traj) if core.construct_is_target(y, primary_n)), None
        ),
    })
    # 3. internal overgrowth, no supply
    x = core.construct_set(tgt, (b0 - 1) % primary_n, core.C_S, primary_n)
    traj = core.construct_simulate(core.construct_step, x, primary_n, T)
    rows.append({
        "name": "do_internal_overgrowth_add_no_supply",
        "intervention_class": "internal_do",
        "external_writes_after_initial": 0,
        "endogenous_dynamics": True,
        "outcome": "overgrowth_sheds_to_setpoint",
        "final_target": core.construct_is_target(traj[-1], primary_n),
        "steps_to_target": next(
            (i for i, y in enumerate(traj) if core.construct_is_target(y, primary_n)), None
        ),
    })
    # 4. external resource injection on intact target
    x = _construct_inject(tgt, primary_n, p_site, core.C_P)
    traj = core.construct_simulate(core.construct_step, x, primary_n, T)
    rows.append({
        "name": "external_resource_P_on_intact",
        "intervention_class": "external_resource_supply",
        "external_writes_after_initial": 0,
        "endogenous_dynamics": True,
        "outcome": "refused_annihilated_target_preserved",
        "final_target": core.construct_is_target(traj[-1], primary_n),
        "max_s_run": max(core.construct_max_run(y, primary_n) for y in traj),
    })
    # 5. external resource injection on boundary-damaged state
    damaged = core.construct_set(tgt, b0, core.C_BG, primary_n)
    x = _construct_inject(damaged, primary_n, p_site, core.C_P)
    traj = core.construct_simulate(core.construct_step, x, primary_n, T)
    rows.append({
        "name": "external_resource_P_on_boundary_damaged",
        "intervention_class": "external_resource_supply",
        "external_writes_after_initial": 0,
        "endogenous_dynamics": True,
        "outcome": "taken_up_and_damage_repaired",
        "final_target": core.construct_is_target(traj[-1], primary_n),
        "final_s_count": _construct_s_counts(traj[-1], primary_n)[0],
    })
    # 6. external scripted reset (exogenous actuator directly writes S cell)
    x = core.construct_set(damaged, b0, core.C_S, primary_n)
    rows.append({
        "name": "external_script_reset_missing_S",
        "intervention_class": "external_forcing",
        "external_writes_after_initial": 1,
        "endogenous_dynamics": False,
        "outcome": "target_restored_by_external_actuator_not_endogenous",
        "final_target": core.construct_is_target(x, primary_n),
    })
    # 7. readout/window change on same state with an environmental resource
    x = _construct_inject(tgt, primary_n, p_site, core.C_P)
    rows.append({
        "name": "readout_change_structure_vs_full_state",
        "intervention_class": "readout_gauge",
        "external_writes_after_initial": 0,
        "endogenous_dynamics": True,
        "outcome": "structure_readout_intact_but_full_state_has_resource",
        "organization_intact_readout": core.construct_organization_intact(x, primary_n),
        "full_target_readout": core.construct_is_target(x, primary_n),
        "resource_count": len(core.construct_resource_cells(x, primary_n)),
    })
    # 8. background/gauge translation (dynamics covariant, target invariant)
    k = 5
    x = _construct_shift(tgt, primary_n, k)
    traj = core.construct_simulate(core.construct_step, x, primary_n, T)
    rows.append({
        "name": "background_gauge_translation",
        "intervention_class": "background_gauge",
        "external_writes_after_initial": 0,
        "endogenous_dynamics": True,
        "outcome": "translation_covariant_target_class_invariant",
        "final_target": core.construct_is_target(traj[-1], primary_n),
        "shift_k": k,
    })
    # 9. external actuator removes all resource cells
    x = _construct_inject(tgt, primary_n, p_site, core.C_P)
    for i in core.construct_resource_cells(x, primary_n):
        x = core.construct_set(x, i, core.C_BG, primary_n)
    rows.append({
        "name": "external_actuator_clear_resources",
        "intervention_class": "external_actuator",
        "external_writes_after_initial": 1,
        "endogenous_dynamics": False,
        "outcome": "environment_resources_cleared_extrinsically",
        "final_target": core.construct_is_target(x, primary_n),
    })
    return {
        "ring_n": primary_n,
        "rows": rows,
        "summary": {
            "internal_do_rows": sum(1 for r in rows if r["intervention_class"] == "internal_do"),
            "external_supply_rows": sum(
                1 for r in rows if r["intervention_class"] == "external_resource_supply"
            ),
            "external_forcing_or_actuator_rows": sum(
                1
                for r in rows
                if r["intervention_class"] in ("external_forcing", "external_actuator")
            ),
            "readout_or_gauge_rows": sum(
                1
                for r in rows
                if r["intervention_class"] in ("readout_gauge", "background_gauge")
            ),
        },
    }


def _construct_minimality_diagnostics(primary_n: int) -> Dict[str, Any]:
    tgt, b0 = core.construct_target_state(primary_n)
    p_site = (b0 + CAPS["construct"]["P_injection_offset"]) % primary_n

    def battery(flags: Dict[str, Any]) -> Dict[str, Any]:
        def stepf(x, n):
            return core.construct_step(x, n, flags)

        # 1 intact + P refusal
        x = _construct_inject(tgt, primary_n, p_site, core.C_P)
        rows = core.construct_simulate(stepf, x, primary_n, 25)
        intact = _construct_trajectory_summary(rows, primary_n)
        intact_ok = bool(intact["final_target_class"] and intact["max_s_run_over_trajectory"] == 3)
        # 2 boundary damage + P repair
        dmg = core.construct_set(tgt, b0, core.C_BG, primary_n)
        x = _construct_inject(dmg, primary_n, p_site, core.C_P)
        rows = core.construct_simulate(stepf, x, primary_n, 25)
        repair = _construct_trajectory_summary(rows, primary_n)
        repair_ok = bool(repair["final_target_class"])
        # 3 interior hole no supply
        hole = core.construct_set(tgt, b0 + 1, core.C_BG, primary_n)
        rows = core.construct_simulate(stepf, hole, primary_n, 10)
        hole_ok = bool(core.construct_is_target(rows[-1], primary_n))
        # 4 overgrowth no supply
        over = core.construct_set(tgt, (b0 - 1) % primary_n, core.C_S, primary_n)
        rows = core.construct_simulate(stepf, over, primary_n, 10)
        over_ok = bool(core.construct_is_target(rows[-1], primary_n))
        # 5 excess P batch k=4
        sites = _construct_sites(primary_n, b0, "P", 4)
        x = tgt
        for s in sites:
            x = _construct_inject(x, primary_n, s, core.C_P)
        rows = core.construct_simulate(stepf, x, primary_n, 2 * primary_n + 30)
        summ = _construct_trajectory_summary(rows, primary_n)
        excess_ok = bool(
            summ["final_target_class"]
            and summ["max_s_run_over_trajectory"] == 3
            and summ["final_resource_count"] == 0
        )
        return {
            "refusal_intact_P": intact_ok,
            "repair_boundary_P": repair_ok,
            "autonomous_interior_hole_fill": hole_ok,
            "shedding_overgrowth": over_ok,
            "excess_supply_resistance": excess_ok,
            "passed": sum(int(v) for v in (intact_ok, repair_ok, hole_ok, over_ok, excess_ok)),
        }

    variant_specs = {
        "full": _construct_flags(),
        "no_refusal": _construct_flags(allow_refusal=False),
        "no_repair": _construct_flags(allow_repair=False),
        "no_hole_fill": _construct_flags(allow_hole_fill=False),
        "no_shedding": _construct_flags(allow_shedding=False),
        "radius2": _construct_flags(radius=2),
    }
    rows = []
    for name in CAPS["construct"]["ablation_variants"]:
        flags = variant_specs[name]
        res = battery(flags)
        rows.append({"variant": name, "flags": {k: v for k, v in flags.items()}, **res})
    # Radius-2 local-window collision diagnostic: at the P resource cell the
    # radius-2 window is identical for intact length-3 and damaged length-2
    # blocks, while the radius-3 window distinguishes them.
    intact_row = core.construct_from_word("." * (primary_n // 3) + "SSS" + "." * (primary_n - primary_n // 3 - 3), primary_n)
    damaged_row = core.construct_from_word("." * (primary_n // 3) + "SS" + "." * (primary_n - primary_n // 3 - 2), primary_n)
    p_pos = (primary_n // 3 - 1) % primary_n
    intact_row = core.construct_set(intact_row, p_pos, core.C_P, primary_n)
    damaged_row = core.construct_set(damaged_row, p_pos, core.C_P, primary_n)

    def window(x: int, i: int, radius: int) -> List[int]:
        return [
            core.construct_get(x, (i + d) % primary_n, primary_n) if abs(d) <= radius else core.C_BG
            for d in range(-3, 4)
        ]

    radius2_collision_window = window(intact_row, p_pos, 2) == window(damaged_row, p_pos, 2)
    radius3_window_diff = window(intact_row, p_pos, 3) != window(damaged_row, p_pos, 3)
    # P-only subautomaton closure: M state never appears when only P is supplied.
    x = tgt
    m_seen = 0
    for t in range(120):
        if t % 4 == 0 and core.construct_get(x, p_site, primary_n) == core.C_BG:
            x = core.construct_set(x, p_site, core.C_P, primary_n)
        if any(core.construct_get(x, i, primary_n) == core.C_M for i in range(primary_n)):
            m_seen += 1
        x = core.construct_step(x, primary_n)
    return {
        "ring_n": primary_n,
        "ablations": rows,
        "radius_diagnostic": {
            "p_position": p_pos,
            "intact_window_radius2": window(intact_row, p_pos, 2),
            "damaged_window_radius2": window(damaged_row, p_pos, 2),
            "radius2_identical_window": radius2_collision_window,
            "radius3_window_differs": radius3_window_diff,
        },
        "state_count_diagnostic": {
            "states": core.CONSTRUCT_STATES,
            "background_structure_resource_distinct_min_states": 3,
            "P_only_subautomaton_M_cell_occurrences": m_seen,
            "P_only_3_state_subautomaton_closed": m_seen == 0,
        },
    }


# ---------------------------------------------------------------------------
# Assemble results
# ---------------------------------------------------------------------------


def compute() -> Dict[str, Any]:
    prior = _provenance_section()
    prior_extracted = prior["extracted_read_only"]

    r54 = _rule54_background_catalog(prior_extracted)
    key_to_label = r54.pop("_key_to_label")
    cycles = r54.pop("_cycles")
    r54_uncond = _rule54_unconditioned_uptake(cycles, key_to_label)
    r54_channel = _rule54_fixed_channel_supply(cycles, key_to_label)
    r54_damage = _rule54_component_damage(cycles, key_to_label)
    r54_scan = _rule54_localized_refusal_scan(cycles, key_to_label)
    r54_neg = _rule54_negative_controls()

    primary_n = CAPS["construct"]["primary_ring_n"]
    c_prim = _construct_primitive_checks()
    c_p1 = _construct_property1(primary_n)
    c_p2 = _construct_property2(primary_n)
    c_p3 = _construct_property3(primary_n)
    c_p4 = _construct_property4(primary_n)
    c_ci = _construct_intervention_separation(primary_n)
    c_min = _construct_minimality_diagnostics(primary_n)

    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "evidence_type": (
            "exact integer/Boolean finite-state arithmetic and SHA-256 over "
            "deterministic ASCII; finite caps; no floating point, no RNG, no "
            "sibling-lane imports"
        ),
        "conventions": CONVENTIONS,
        "caps": CAPS,
        "prior_provenance": prior,
        "rule54": {
            "background": r54["background"],
            "stepper_verification": r54["stepper_verification"],
            "catalog": r54["catalog"],
            "resource_injection_verification": r54["resource_injection_verification"],
            "unconditioned_uptake_phase_scan": r54_uncond,
            "fixed_channel_supply": r54_channel,
            "component_damage": r54_damage,
            "localized_refusal_scan": r54_scan,
            "negative_controls": r54_neg,
        },
        "construct": {
            "primitive_checks": c_prim,
            "property_1_state_conditioned_uptake": c_p1,
            "property_2_damage_restoration": c_p2,
            "property_3_overgrowth_resistance": c_p3,
            "property_4_fluctuation_persistence": c_p4,
            "causal_intervention_separation": c_ci,
            "minimality_diagnostics": c_min,
        },
        "negative_controls": r54_neg,
    }

    p1_rows = c_p1["state_action_table"]

    def _find_row(state_name: str, action_name: str):
        return next(
            r
            for r in p1_rows
            if r["internal_state"] == state_name and r["external_action"] == action_name
        )

    results["witness_summary"] = {
        "rule54_A4_cycle_rows_sha256": next(
            o["cycle_rows_sha256"] for o in r54["catalog"]["orders"] if o["order"] == 4
        ),
        "rule54_A4_cycle_key_sha256": next(
            o["cycle_key_sha256"] for o in r54["catalog"]["orders"] if o["order"] == 4
        ),
        "rule54_unconditioned_uptake_checks": r54_uncond["totals"]["checks"],
        "rule54_unconditioned_uptake_refusals": r54_uncond["totals"]["refusal_same_order"],
        "rule54_localized_scan_safe_injections": r54_scan["totals"]["safe_injections"],
        "rule54_localized_scan_refusals": r54_scan["totals"]["REFUSAL_SAME"],
        "construct_rule_table_sha256": c_prim["rule_table"]["rule_table_sha256"],
        "construct_property1_intact_P_trajectory_sha256": _find_row(
            "intact_setpoint", "inject_P_at_fixed_site"
        )["trajectory_sha256"],
        "construct_property1_boundary_damaged_P_trajectory_sha256": _find_row(
            "boundary_left_deleted", "inject_P_at_fixed_site"
        )["trajectory_sha256"],
        "construct_property2_interior_auto_trajectory_sha256": next(
            r["trajectory_sha256"]
            for r in c_p2["damage_supply_table"]
            if r["damage"] == "interior_middle_delete" and r["supply_mode"] == "none"
        ),
        "construct_property3_excess_P_k4_trajectory_sha256": next(
            b["trajectory_sha256"]
            for b in c_p3["batch_records"]
            if b["species"] == "P" and b["k"] == 4
        ),
        "construct_property4_periodic_repair_trajectory_sha256": c_p4[
            "periodic_damage_repair"
        ]["trajectory_sha256"],
        "construct_property4_combined_schedule_trajectory_sha256": c_p4[
            "combined_supply_and_damage_schedule"
        ]["trajectory_sha256"],
        "construct_property4_alternating_schedule_trajectory_sha256": c_p4[
            "alternating_supply_schedule"
        ]["trajectory_sha256"],
    }

    # Exact checks summary.
    checks: List[Tuple[str, bool]] = []
    checks.append(("rule54_background_p4_L4_not_pure_shift", not r54["background"]["background_failures"] and not r54["background"]["pure_shift_applicable"]))
    checks.append(("rule54_stepper_all_checked", not r54["stepper_verification"]["failures"] and r54["stepper_verification"]["checks"] == 240))
    checks.append(("rule54_catalog_distinct_A2_to_A20", r54["catalog"]["all_orders_distinct"] and r54["catalog"]["named_class_count"] == r54["catalog"]["expected_named_class_count"]))
    checks.append(("rule54_A2_to_A12_match_prior", len(r54["catalog"]["prior_round14_comparison"]["mismatched"]) == 0 and r54["catalog"]["prior_round14_comparison"]["checked"] == 11 and r54["catalog"]["prior_round14_comparison"]["A4_match"]))
    checks.append(("rule54_resource_injection_formula", not r54["resource_injection_verification"]["failures"] and r54["resource_injection_verification"]["checks"] == 48))
    checks.append(("rule54_safe_uptake_unconditional_phase_all", r54_uncond["totals"]["checks"] > 0 and r54_uncond["totals"]["refusal_same_order"] == 0 and not r54_uncond["totals"]["failures"]))
    checks.append(("rule54_fixed_channel_monotone_growth", all(r54_channel[sp]["strictly_increasing_order"] for sp in ("M", "P")) and r54_channel["M"]["rounds_requested"] == 10))
    checks.append(("rule54_phase0_component_repair_118", r54_damage["phase0_totals"]["checks"] == 118 and r54_damage["phase0_totals"]["success_to_target"] == 118 and not r54_damage["phase0_totals"]["failures"]))
    checks.append(("rule54_interior_flips_not_target_restored", r54_damage["interior_flip_totals"]["repaired_to_target"] == 0))
    checks.append(("rule54_localized_refusal_scan_zero_refusals", r54_scan["totals"]["safe_injections"] > 0 and r54_scan["totals"]["REFUSAL_SAME"] == 0 and r54_scan["totals"]["candidates"] > 0))
    checks.append(("negative_controls_rule0_255_204_184", all(not r54_neg[k]["failures"] for k in ("rule0_all_zero_collapse", "rule255_all_ones_collapse", "rule204_identity", "rule184_particle_number_conservation"))))
    checks.append(("construct_rule_table_4pow7", c_prim["rule_table"]["neighborhood_entries"] == 16384 and bool(c_prim["rule_table"]["rule_table_sha256"])))
    checks.append(("construct_background_and_target_stable", not c_prim["failures"]))
    checks.append(("construct_free_particle_ballistic", not c_prim["free_particle_motion"]["failures"]))
    checks.append(("construct_translation_covariant", not c_prim["translation_covariance"]["failures"]))
    checks.append(("construct_property1_state_conditioned_uptake", c_p1["summary"]["internal_state_conditioned"]))
    checks.append(("construct_property2_interior_autonomous_restoration", c_p2["translation_aggregate"]["none_interior_restored"] == c_p2["translation_aggregate"]["none_interior_total"] and c_p2["translation_aggregate"]["none_interior_total"] > 0))
    checks.append(("construct_property2_boundary_resource_restoration", c_p2["translation_aggregate"]["P_boundary_restored"] == c_p2["translation_aggregate"]["P_boundary_total"] and c_p2["translation_aggregate"]["M_boundary_restored"] == c_p2["translation_aggregate"]["M_boundary_total"] and c_p2["translation_aggregate"]["P_boundary_total"] > 0))
    checks.append(("construct_property3_excess_supply_resisted", not c_p3["failures"] and all(r["overgrowth_resisted"] for r in c_p3["batch_records"]) and c_p3["mixed_batch"]["overgrowth_resisted"] and c_p3["continuous_channel"]["overgrowth_resisted"]))
    checks.append(("construct_property3_overgrowth_sheds", all(r["shed_ok"] for r in c_p3["overgrowth_shedding"])))
    checks.append(("construct_property3_ring_scaling", all(r.get("ok") for r in c_p3["ring_scaling"])))
    checks.append(("construct_property4_combined_schedule", c_p4["combined_supply_and_damage_schedule"]["persistence_ok"]))
    checks.append(("construct_property4_alternating_schedule", c_p4["alternating_supply_schedule"]["persistence_ok"]))
    checks.append(("construct_property4_periodic_repair", c_p4["periodic_damage_repair"]["persistence_ok"]))
    checks.append(("construct_property4_ring_scaling", all(r["final_organization_intact"] for r in c_p4["ring_scaling_persistence"])))
    checks.append(("construct_causal_intervention_separation", all(r.get("endogenous_dynamics") == (r["intervention_class"] in ("internal_do", "external_resource_supply", "readout_gauge", "background_gauge")) for r in c_ci["rows"])))
    checks.append(("construct_ablation_full_passes_all", next(r for r in c_min["ablations"] if r["variant"] == "full")["passed"] == 5))
    checks.append(("construct_ablation_variants_fail_targeted", next(r for r in c_min["ablations"] if r["variant"] == "no_refusal")["refusal_intact_P"] is False and next(r for r in c_min["ablations"] if r["variant"] == "no_repair")["repair_boundary_P"] is False and next(r for r in c_min["ablations"] if r["variant"] == "no_hole_fill")["autonomous_interior_hole_fill"] is False and next(r for r in c_min["ablations"] if r["variant"] == "no_shedding")["shedding_overgrowth"] is False))
    checks.append(("construct_radius2_window_collision", c_min["radius_diagnostic"]["radius2_identical_window"] and c_min["radius_diagnostic"]["radius3_window_differs"]))
    checks.append(("construct_P_only_3state_subautomaton_closed", c_min["state_count_diagnostic"]["P_only_3_state_subautomaton_closed"]))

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
    results_bytes = (json.dumps(results, indent=2, sort_keys=True) + "\n").encode("utf-8")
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
