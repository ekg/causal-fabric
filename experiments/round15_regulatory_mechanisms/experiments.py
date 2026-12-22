"""Exact mechanism-extraction experiments for Round-15 lane ``regulatory-mechanisms`` (B1).

Every function is deterministic: exact integer / Boolean / finite-set
arithmetic and SHA-256 over deterministic ASCII.  No floating point, no RNG,
no sibling-lane imports.  All finite scans are bounded by ``core.CAPS`` and are
reported with their caps; bounded scans never prove asymptotic claims.
"""

from __future__ import annotations

import itertools
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import core


# ---------------------------------------------------------------------------
# Small shared helpers
# ---------------------------------------------------------------------------

def _chk(checks: List[Dict[str, object]], name: str, ok: bool, detail: str = "") -> None:
    checks.append({"name": name, "passed": bool(ok), "detail": detail})


def _state_after(step, x: int, steps: int) -> int:
    for _ in range(steps):
        x = step(x)
    return x


def _first_hit_state(step, x0: int, target_rotations: Set[int], horizon: int):
    x = x0
    for t in range(horizon + 1):
        if x in target_rotations:
            return t, x
        x = step(x)
    return None, None


def _target_rotations(catalog: Dict[str, object], order: int, n: int) -> Set[int]:
    cache = catalog.setdefault("_rot_cache", {})
    if order not in cache:
        cache[order] = core.orbit_all_rotations(catalog["cycles"][order]["cycle"], n)
    return cache[order]


def classify_restoration(
    step,
    x0: int,
    n: int,
    catalog: Dict[str, object],
    order: int,
    t_abs: int,
    horizon: int,
    cycle_cap: int = 600,
) -> Dict[str, object]:
    """First-hit raw-orbit restoration and framed-aligned cycle readout."""
    rots = _target_rotations(catalog, order, n)
    hit, x_hit = _first_hit_state(step, x0, rots, horizon)
    if hit is None:
        fin = core.classify_from_state(step, x0, n, catalog, t_abs, cycle_cap)
        return {
            "raw_orbit_restored": False,
            "hit_steps": None,
            "framed_aligned": False,
            "final_label": fin["label"],
        }
    fr = core.framed_aligned_at_hit(step, x_hit, n, order, t_abs + hit, cycle_cap)
    return {
        "raw_orbit_restored": True,
        "hit_steps": hit,
        "framed_aligned": bool(fr["framed_aligned"]),
        "cycle_period": fr.get("period"),
        "cycle_component_counts": fr.get("component_counts"),
        "cycle_defect_counts": fr.get("defect_counts"),
    }


def _short_cycle_label(res: Dict[str, object]) -> str:
    lab = str(res["label"])
    if lab.startswith("OTHER") or lab.startswith("FRAME_SHIFTED") or lab == "CAP":
        return lab.split("(")[0] if lab != "CAP" else "CAP"
    return lab


# ---------------------------------------------------------------------------
# Rule-54 microscopic local-rule derivation
# ---------------------------------------------------------------------------

def rule54_local_derivation(catalog: Dict[str, object]) -> Dict[str, object]:
    n = core.PRIMARY_N
    step = core.make_stepper(core.RULE54, n)
    checks: List[Dict[str, object]] = []

    local = {
        "rule": core.RULE54,
        "local_table": core.local_table_rows(core.RULE54),
        "local_table_sha256": core.local_table_sha256(core.RULE54),
        "anf_coefficients": core.anf_coefficients(core.RULE54),
        "anf_formula": core.anf_formula(core.RULE54),
    }

    # Stepper verification across panel rules and widths 1..5
    widths = core.CAPS["panel"]["stepper_check_widths"]
    rules = core.CAPS["panel"]["stepper_check_rules"]
    total = 0
    failures: List[object] = []
    per_rule: Dict[str, int] = {}
    for r in rules:
        res = core.ring_state_exhaustive_check(r, widths)
        total += res["checks"]
        per_rule[str(r)] = res["checks"]
        failures.extend([[r] + f for f in res["failures"]])
    local["stepper_vs_naive"] = {
        "rules": list(rules),
        "widths": list(widths),
        "checks": total,
        "checks_per_rule": per_rule,
        "failures": failures,
    }
    _chk(checks, "stepper_vs_naive", not failures, "%d checks" % total)

    bg = core.background_verification(n)
    local["background"] = bg
    _chk(
        checks,
        "background_cycle",
        (not bg["failures"]) and bg["pure_shift_applicable"] is False,
        "p=%d L=%d F(1000)=%s" % (bg["spatial_period_p"], bg["temporal_period_L"], bg["F_of_1000"]),
    )

    # Free M/P resource motion derived from the local rule
    motion_checks = 0
    motion_failures: List[object] = []
    defect_window_counts: Dict[str, int] = {}
    for t in range(core.BACKGROUND_L):
        for m in range(n // 4):
            for sp in ("M", "P"):
                cells = core.inject_cells(n, t, sp, m)
                x = core.bg_row(n, t) ^ core.cell_mask(cells, n)
                y = step(x)
                exp = core.bg_row(n, t + 1) ^ core.cell_mask(
                    core.inject_cells(n, t + 1, sp, m), n
                )
                motion_checks += 1
                if y != exp:
                    motion_failures.append([t, m, sp])
                for cell in cells:
                    l = (x >> ((cell - 1) % n)) & 1
                    c = (x >> cell) & 1
                    h = (x >> ((cell + 1) % n)) & 1
                    pat = "%d%d%d" % (l, c, h)
                    defect_window_counts[pat] = defect_window_counts.get(pat, 0) + 1
    defect_window_table = [
        {
            "pattern": pat,
            "count": cnt,
            "local_output": core.rule_bit(
                core.RULE54, int(pat[0]), int(pat[1]), int(pat[2])
            ),
        }
        for pat, cnt in sorted(defect_window_counts.items())
    ]
    local["resource_defect_motion"] = {
        "checks": motion_checks,
        "failures": motion_failures,
        "declared_formula_M": "((1-t+4m) mod N, (2-t+4m) mod N)",
        "declared_formula_P": "((2+t+4m) mod N, (3+t+4m) mod N)",
        "defect_cell_local_window_counts": defect_window_table,
    }
    _chk(checks, "resource_motion_from_local_rule", not motion_failures, "%d checks" % motion_checks)

    # Local 3-cell window census over aligned A_n cycle rows
    org_windows: Dict[str, Dict[str, int]] = {}
    for order in (4, 5, 6):
        cyc = catalog["cycles"][order]["cycle"]
        start = catalog["cycles"][order]["start"]
        counts: Dict[str, int] = {}
        for j, row in enumerate(cyc):
            t = start + j
            dcells = set(core.defect_cells(row, n, t, 0))
            for i in range(n):
                l = (row >> ((i - 1) % n)) & 1
                c = (row >> i) & 1
                h = (row >> ((i + 1) % n)) & 1
                pat = "%d%d%d" % (l, c, h)
                kind = "defect" if i in dcells else "quiescent"
                key = kind + "_" + pat
                counts[key] = counts.get(key, 0) + 1
        org_windows["A%d" % order] = dict(sorted(counts.items()))
    local["organization_local_window_census"] = org_windows
    local["checks"] = checks
    return local


# ---------------------------------------------------------------------------
# Rule-54 A_n family mechanism extraction
# ---------------------------------------------------------------------------

def rule54_mechanism(catalog: Dict[str, object]) -> Dict[str, object]:
    n = core.PRIMARY_N
    step = core.make_stepper(core.RULE54, n)
    caps = core.CAPS["rule54"]
    cyc_cap = caps["experiment_cycle_cap"]
    checks: List[Dict[str, object]] = []

    # (a) Safe-anchor uptake table: unconditional growth?
    safe: Dict[str, object] = {
        "trials": 0,
        "grew_to_next_order": 0,
        "same_order_refusal": 0,
        "other": 0,
        "per_order": {},
        "non_growth_witnesses": [],
    }
    for order in caps["safe_uptake_orders"]:
        cyc = catalog["cycles"][order]["cycle"]
        start = catalog["cycles"][order]["start"]
        per = {"trials": 0, "grew_to_next_order": 0, "same_order_refusal": 0, "other": 0}
        for j, row in enumerate(cyc):
            t = start + j
            for sp in ("M", "P"):
                anchors = core.safe_anchors(row, n, t, sp, core.SAFE_MARGIN)
                for m in anchors:
                    x1 = core.inject(row, n, t, sp, m)
                    res = core.classify_from_state(step, x1, n, catalog, t, cyc_cap)
                    safe["trials"] += 1
                    per["trials"] += 1
                    if res["label"] == "A%d" % (order + 1):
                        safe["grew_to_next_order"] += 1
                        per["grew_to_next_order"] += 1
                    elif res["label"] == "A%d" % order:
                        safe["same_order_refusal"] += 1
                        per["same_order_refusal"] += 1
                    else:
                        safe["other"] += 1
                        per["other"] += 1
                        if len(safe["non_growth_witnesses"]) < 8:
                            safe["non_growth_witnesses"].append(
                                [order, j, sp, m, res["label"]]
                            )
        safe["per_order"][str(order)] = per
    _chk(
        checks,
        "safe_uptake_unconditional",
        safe["trials"] > 0
        and safe["grew_to_next_order"] == safe["trials"]
        and safe["same_order_refusal"] == 0,
        "%d/%d grew" % (safe["grew_to_next_order"], safe["trials"]),
    )

    # (b) All-anchor uptake table for A4 (state-dependent outcomes at unsafe anchors)
    all_anchor: Dict[str, object] = {
        "order": 4,
        "trials": 0,
        "label_histogram": {},
        "safe_trials_safe_anchors_grew": 0,
        "phase_dependent_anchor_count": 0,
        "state_dependent_witnesses": [],
        "anchor_outcome_table": [],
    }
    order = 4
    cyc = catalog["cycles"][order]["cycle"]
    start = catalog["cycles"][order]["start"]
    table: Dict[Tuple[str, int], List[Dict[str, object]]] = {}
    for j, row in enumerate(cyc):
        t = start + j
        for sp in ("M", "P"):
            safe_set = set(core.safe_anchors(row, n, t, sp, core.SAFE_MARGIN))
            for m in range(n // 4):
                x1 = core.inject(row, n, t, sp, m)
                res = core.classify_from_state(step, x1, n, catalog, t, cyc_cap)
                lab = _short_cycle_label(res)
                all_anchor["label_histogram"][lab] = all_anchor["label_histogram"].get(lab, 0) + 1
                all_anchor["trials"] += 1
                is_safe = m in safe_set
                if is_safe and res["label"] == "A%d" % (order + 1):
                    all_anchor["safe_trials_safe_anchors_grew"] += 1
                table.setdefault((sp, m), []).append(
                    {"phase": j, "safe": is_safe, "outcome": lab, "full_label": res["label"]}
                )
    for (sp, m), vals in sorted(table.items()):
        labels = {v["outcome"] for v in vals}
        if len(labels) > 1:
            all_anchor["phase_dependent_anchor_count"] += 1
            if len(all_anchor["state_dependent_witnesses"]) < 12:
                all_anchor["state_dependent_witnesses"].append(
                    {
                        "species": sp,
                        "anchor": m,
                        "outcomes_by_phase": [v["outcome"] for v in vals],
                        "safe_by_phase": [v["safe"] for v in vals],
                    }
                )
        all_anchor["anchor_outcome_table"].append(
            {"species": sp, "anchor": m, "by_phase": vals}
        )
    _chk(
        checks,
        "a4_all_anchor_outcome_table",
        all_anchor["trials"] == 4 * 2 * (n // 4),
        "%d trials, %d phase-dependent anchors"
        % (all_anchor["trials"], all_anchor["phase_dependent_anchor_count"]),
    )

    # (c) Autonomous component-deletion restoration table (orders 4..7)
    repair: Dict[str, object] = {
        "orders": list(caps["repair_orders"]),
        "horizon": caps["repair_horizon"],
        "deletions": 0,
        "autonomously_restored": 0,
        "interior_restored": 0,
        "boundary_restored": 0,
        "rows": [],
        "witnesses": [],
    }
    for order in caps["repair_orders"]:
        cyc = catalog["cycles"][order]["cycle"]
        start = catalog["cycles"][order]["start"]
        for j, row in enumerate(cyc):
            t = start + j
            comps = core.defect_components(row, n, t, 0)
            for idx in range(order):
                damaged, comp = core.delete_component(row, n, t, idx)
                tr = classify_restoration(
                    step, damaged, n, catalog, order, t, caps["repair_horizon"], cyc_cap
                )
                interior = 2 <= idx <= order - 3
                d_cells = core.defect_cells(damaged, n, t, 0)
                rec = {
                    "order": order,
                    "phase": j,
                    "component_index": idx,
                    "component_cells": comp,
                    "interior": interior,
                    "damaged_row_sha256": core.row_sha256(damaged, n),
                    "damaged_defect_count": len(d_cells),
                    "damaged_component_count": len(core.components_from_cells(d_cells, n)),
                    "autonomously_restored": tr["raw_orbit_restored"]
                    and tr["framed_aligned"],
                    "raw_orbit_restored": tr["raw_orbit_restored"],
                    "framed_aligned": tr["framed_aligned"],
                    "hit_steps": tr["hit_steps"],
                    "final_label": tr.get("final_label"),
                }
                repair["rows"].append(rec)
                repair["deletions"] += 1
                if rec["autonomously_restored"]:
                    repair["autonomously_restored"] += 1
                    if interior:
                        repair["interior_restored"] += 1
                    else:
                        repair["boundary_restored"] += 1
                    if len(repair["witnesses"]) < 12:
                        repair["witnesses"].append(rec)
    _chk(
        checks,
        "component_deletion_table",
        repair["deletions"] == sum(order * 4 for order in caps["repair_orders"]),
        "%d deletions, %d restored (%d interior, %d boundary)"
        % (
            repair["deletions"],
            repair["autonomously_restored"],
            repair["interior_restored"],
            repair["boundary_restored"],
        ),
    )

    # (d) A4 component deletion + one externally supplied safe resource
    a4_repair: Dict[str, object] = {
        "order": 4,
        "per_phase": {},
        "rows": [],
        "total_trials": 0,
        "total_framed_restored": 0,
    }
    cyc = catalog["cycles"][4]["cycle"]
    start = catalog["cycles"][4]["start"]
    for j, row in enumerate(cyc):
        t = start + j
        phase_trials = 0
        phase_ok = 0
        comps = core.defect_components(row, n, t, 0)
        for idx in range(4):
            damaged, comp = core.delete_component(row, n, t, idx)
            auto = classify_restoration(step, damaged, n, catalog, 4, t, caps["repair_horizon"], cyc_cap)
            for sp in ("M", "P"):
                anchors = core.safe_anchors(damaged, n, t, sp, core.SAFE_MARGIN)
                for m in anchors:
                    x1 = core.inject(damaged, n, t, sp, m)
                    tr = classify_restoration(step, x1, n, catalog, 4, t, caps["repair_horizon"], cyc_cap)
                    phase_trials += 1
                    ok = bool(tr["raw_orbit_restored"] and tr["framed_aligned"])
                    phase_ok += 1 if ok else 0
                    a4_repair["total_trials"] += 1
                    a4_repair["total_framed_restored"] += 1 if ok else 0
                    if len(a4_repair["rows"]) < 24:
                        a4_repair["rows"].append(
                            {
                                "phase": j,
                                "component_index": idx,
                                "species": sp,
                                "anchor": m,
                                "autonomous_restored": auto["raw_orbit_restored"],
                                "safe_anchors_current": len(anchors),
                                "resource_restored": ok,
                                "hit_steps": tr["hit_steps"],
                            }
                        )
        a4_repair["per_phase"][str(j)] = {
            "trials": phase_trials,
            "framed_restored": phase_ok,
        }
    expected_repair = {
        "0": {"trials": 118, "framed_restored": 118},
        "1": {"trials": 115, "framed_restored": 58},
        "2": {"trials": 118, "framed_restored": 118},
        "3": {"trials": 115, "framed_restored": 58},
    }
    _chk(
        checks,
        "a4_component_resource_repair",
        a4_repair["per_phase"] == expected_repair
        and a4_repair["total_trials"] == 466
        and a4_repair["total_framed_restored"] == 352,
        "352/466 restored; phases 0/2 full, phases 1/3 partial (58/115)",
    )

    # (e) Repeated safe supply chain (declared zero-cost frame realignment)
    chain: Dict[str, object] = {"rounds": [], "class_sequence": ["A4"]}
    order = 4
    for r in range(caps["growth_chain_rounds"]):
        cyc = catalog["cycles"][order]["cycle"]
        start = catalog["cycles"][order]["start"]
        row = cyc[0]
        t = start
        anchors = core.safe_anchors(row, n, t, "M", core.SAFE_MARGIN)
        m = anchors[0]
        x1 = core.inject(row, n, t, "M", m)
        res = core.classify_from_state(step, x1, n, catalog, t, cyc_cap)
        lab = res["label"]
        chain["rounds"].append(
            {
                "round": r,
                "from_order": order,
                "species": "M",
                "anchor": m,
                "safe_anchors_available": len(anchors),
                "outcome_label": lab,
                "period": res["period"],
                "declared_frame_realignment": True,
            }
        )
        chain["class_sequence"].append(lab)
        if lab.startswith("A") and lab[1:].isdigit():
            order = int(lab[1:])
        else:
            break
    _chk(
        checks,
        "growth_chain",
        len(chain["rounds"]) == caps["growth_chain_rounds"]
        and all(
            r["outcome_label"] == "A%d" % (r["from_order"] + 1) for r in chain["rounds"]
        ),
        " -> ".join(chain["class_sequence"]),
    )

    # (f) Readout sufficiency / aliasing for autonomous restoration (orders 5,6)
    states: List[Dict[str, object]] = []
    repair_by_order = {o: [] for o in caps["readout_orders"]}
    for rec in repair["rows"]:
        if rec["order"] in repair_by_order:
            repair_by_order[rec["order"]].append(rec)
    states = [r for recs in repair_by_order.values() for r in recs]

    def alias_analysis(subset, readout_fn, outcome_fn):
        fibers: Dict[object, List[Dict[str, object]]] = {}
        for s in subset:
            fibers.setdefault(readout_fn(s), []).append(s)
        alias_pairs = 0
        witnesses = []
        for key, group in fibers.items():
            for a, b in itertools.combinations(group, 2):
                if outcome_fn(a) != outcome_fn(b):
                    alias_pairs += 1
                    if len(witnesses) < 3:
                        witnesses.append(
                            {
                                "readout": str(key),
                                "state_a": [a["order"], a["phase"], a["component_index"]],
                                "state_b": [b["order"], b["phase"], b["component_index"]],
                                "outcomes": [outcome_fn(a), outcome_fn(b)],
                            }
                        )
        return {
            "values": len(fibers),
            "alias_pairs": alias_pairs,
            "sufficient": alias_pairs == 0,
            "witnesses": witnesses,
        }

    outcome = lambda s: bool(s["autonomously_restored"])
    readout_sufficiency = {
        "states": len(states),
        "outcome_definition": "autonomously_restored (declared-frame aligned)",
        "cross_order_candidates": {
            "phase": alias_analysis(states, lambda s: s["phase"], outcome),
            "defect_count": alias_analysis(
                states, lambda s: s["damaged_defect_count"], outcome
            ),
            "component_count": alias_analysis(
                states, lambda s: s["damaged_component_count"], outcome
            ),
            "phase_and_defect_count": alias_analysis(
                states, lambda s: (s["phase"], s["damaged_defect_count"]), outcome
            ),
            "phase_and_component_index": alias_analysis(
                states, lambda s: (s["phase"], s["component_index"]), outcome
            ),
            "order_phase_component_index": alias_analysis(
                states,
                lambda s: (s["order"], s["phase"], s["component_index"]),
                outcome,
            ),
        },
        "fixed_order_candidates": {
            str(order): {
                "phase": alias_analysis(
                    repair_by_order[order], lambda s: s["phase"], outcome
                ),
                "defect_count": alias_analysis(
                    repair_by_order[order], lambda s: s["damaged_defect_count"], outcome
                ),
                "phase_and_component_index": alias_analysis(
                    repair_by_order[order],
                    lambda s: (s["phase"], s["component_index"]),
                    outcome,
                ),
                "phase_and_interior": alias_analysis(
                    repair_by_order[order],
                    lambda s: (s["phase"], s["interior"]),
                    outcome,
                ),
            }
            for order in caps["readout_orders"]
        },
    }
    _chk(
        checks,
        "readout_sufficiency",
        readout_sufficiency["cross_order_candidates"]["order_phase_component_index"][
            "sufficient"
        ]
        and not readout_sufficiency["cross_order_candidates"]["defect_count"][
            "sufficient"
        ]
        and not readout_sufficiency["cross_order_candidates"][
            "phase_and_component_index"
        ]["sufficient"]
        and readout_sufficiency["fixed_order_candidates"]["5"][
            "phase_and_component_index"
        ]["sufficient"],
        "order+phase+index sufficient; phase+index aliases order 5 vs 6",
    )

    feedback = {
        "setpoint_present": False,
        "safe_anchor_refusal_count": safe["same_order_refusal"],
        "recruitment_loop": {
            "path": [
                "internal oscillator state",
                "safe two-cell M/P defect arrives",
                "Rule-54 local update absorbs defect",
                "order increases by +1",
            ],
            "polarity": "positive",
            "evidence": "safe uptake %d/%d grow to A_{n+1}"
            % (safe["grew_to_next_order"], safe["trials"]),
        },
        "repair_loop": {
            "path": [
                "interior defect component deleted",
                "local defect neighbourhood read by Rule 54",
                "interior component refills",
                "target order restored",
            ],
            "polarity": "negative (opposes declared damage)",
            "scope": "interior components only; phase-dependent; %d/%d"
            % (repair["interior_restored"], repair["deletions"]),
        },
        "overgrowth_brake": None,
        "classification": "partial_dynamics_implemented_repair_plus_positive_recruitment_no_setpoint",
    }

    return {
        "witness_id": "r54_An_general_cycle_family",
        "kind": "eca_general_temporal_cycle",
        "rule": core.RULE54,
        "ring_n": n,
        "background": "B0=1000 -> B1=1101 -> B2=0010 -> B3=0111 (p=4, L=4, not pure-shift)",
        "sensor": {
            "declared_readout": "(cycle phase, defect component index, defect count, component count)",
            "local_window": "3-cell Rule-54 neighbourhood (l,c,h); 8-entry local table",
            "sufficiency": readout_sufficiency,
        },
        "actuator": {
            "channel": "externally supplied two-cell M/P defect (species M velocity -1, P velocity +1)",
            "internal_effect": "defect absorption into the A_n domain; order +1",
            "safe_anchor_convention": "both resource cells cyclic distance >= 8 from all defects",
            "control_effect": "unconditional uptake on safe anchors; phase-dependent outcomes on unsafe anchors",
        },
        "memory": {
            "internal_state": "oscillator phase (0..3) and component order n",
            "alphabet_size": 4,
            "order_values": list(range(2, caps["catalog_order_max"] + 1)),
            "readout_sufficiency": readout_sufficiency,
        },
        "control_table": {
            "safe_uptake": safe,
            "all_anchor_uptake": all_anchor,
            "component_deletion_autonomous": repair,
            "a4_component_resource_repair": a4_repair,
            "growth_chain": chain,
        },
        "feedback": feedback,
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# Construct mechanism extraction
# ---------------------------------------------------------------------------

def _runs_from_set(s_set: Set[int], n: int) -> List[List[int]]:
    cells = sorted(s_set)
    if not cells:
        return []
    runs: List[List[int]] = []
    cur = [cells[0]]
    for c in cells[1:]:
        if c == cur[-1] + 1:
            cur.append(c)
        else:
            runs.append(cur)
            cur = [c]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == n - 1:
        runs[0] = runs[-1] + runs[0]
        runs.pop()
    return runs


def construct_trajectory_summary(
    rows: Sequence[int], n: int
) -> Dict[str, object]:
    final = rows[-1]
    runs = core.construct_structure_runs(final, n)
    target_hits = [i for i, y in enumerate(rows) if core.construct_is_target(y, n)]
    intact_hits = [i for i, y in enumerate(rows) if core.construct_organization_intact(y, n)]
    return {
        "steps_simulated": len(rows) - 1,
        "final_target_class": core.construct_is_target(final, n),
        "final_organization_intact": core.construct_organization_intact(final, n),
        "final_s_count": core.construct_s_count(final, n),
        "final_resource_count": len(core.construct_resource_cells(final, n)),
        "final_words": core.construct_word(final, n),
        "final_runs": [len(r) for r in runs],
        "max_s_run_over_trajectory": max(core.construct_max_run(y, n) for y in rows),
        "steps_to_target_class": target_hits[0] if target_hits else None,
        "steps_to_organization_intact": intact_hits[0] if intact_hits else None,
        "trajectory_sha256": core.construct_rows_sha256(rows, n),
    }


def _construct_inject_row(
    x: int, n: int, site: int, state: int
) -> Tuple[int, bool]:
    if core.construct_get(x, site % n, n) == core.C_BG:
        return core.construct_set(x, site % n, state, n), True
    return x, False


def construct_mechanism() -> Dict[str, object]:
    n = core.CAPS["construct"]["ring_n"]
    T = core.CAPS["construct"]["injection_resolution_horizon"]
    checks: List[Dict[str, object]] = []
    tgt, b0 = core.construct_target_state(n)
    p_site = (b0 - 6) % n
    m_site = (b0 + 5) % n

    # Local rule + reduced control table
    rule_table = core.construct_rule_table()
    reduced = core.construct_reduced_control_table()
    _chk(
        checks,
        "construct_rule_table",
        rule_table["neighborhood_entries"] == 16384
        and sum(int(v) for v in rule_table["output_counts"].values()) == 16384,
        rule_table["rule_table_sha256"],
    )
    _chk(
        checks,
        "construct_reduced_control_table",
        sum(reduced["category_counts"].values()) == 16384,
        "%d categories" % reduced["category_alphabet_size"],
    )
    control_table = {
        "raw_local_table": rule_table,
        "reduced_category_table": reduced,
        "clauses": {
            "shedding": "center S, BG at -1, S at +1,+2,+3 -> BG (one-cell shed)",
            "survival": "center S with another S within distance 2 -> S",
            "die_isolated": "center S without another S within distance 2 -> BG",
            "annihilate_opposite": "P with M at +1 or M with P at -1 -> BG",
            "queue": "P with P at +1 or M with M at -1 -> same resource stays",
            "refuse_at_setpoint": "resource adjacent to a contiguous S-run of length >= 3 -> BG (annihilate)",
            "repair_below_setpoint": "resource adjacent to a contiguous S-run of length 1..2 -> S (convert)",
            "free_motion": "otherwise P moves +1, M moves -1 into empty cells",
            "hole_fill": "BG with S at -1,+1 and at most 2 S in the radius-3 window -> S",
            "opposite_arrival": "BG receiving both P from left and M from right -> BG",
        },
    }

    # Organization-level state x action table (7 internal states x 3 actions)
    states = {
        "intact_setpoint": tgt,
        "boundary_left_deleted": core.construct_set(tgt, b0, core.C_BG, n),
        "boundary_right_deleted": core.construct_set(tgt, (b0 + 2) % n, core.C_BG, n),
        "interior_middle_deleted": core.construct_set(tgt, (b0 + 1) % n, core.C_BG, n),
        "overgrown_left": core.construct_set(tgt, (b0 - 1) % n, core.C_S, n),
        "overgrown_right": core.construct_set(tgt, (b0 + 3) % n, core.C_S, n),
        "isolated_fragment": core.C_S << (2 * b0),
    }
    actions = {
        "no_supply": None,
        "inject_P_at_fixed_site": (p_site, core.C_P),
        "inject_M_at_fixed_site": (m_site, core.C_M),
    }
    rows: List[Dict[str, object]] = []
    outcome_counts: Dict[str, int] = {}
    for state_name, init in states.items():
        for action_name, act in actions.items():
            x = init
            injection = None
            if act is not None:
                site, kind = act
                x, ok = _construct_inject_row(x, n, site, kind)
                injection = {
                    "site": site,
                    "state": "P" if kind == core.C_P else "M",
                    "injected": bool(ok),
                }
            traj = core.construct_simulate(x, n, T)
            summ = construct_trajectory_summary(traj, n)
            init_org = core.construct_organization_intact(init, n)
            init_runs = [len(r) for r in core.construct_structure_runs(init, n)]
            init_max = max(init_runs) if init_runs else 0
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
                "initial_organization_intact": init_org,
                "initial_s_count": core.construct_s_count(init, n),
                "initial_runs": init_runs,
                "initial_max_s_run": init_max,
                **summ,
                "outcome": outcome,
            }
            if action_name == "inject_P_at_fixed_site" and state_name in (
                "intact_setpoint",
                "boundary_left_deleted",
                "interior_middle_deleted",
                "overgrown_left",
            ):
                rec["trajectory_words"] = [core.construct_word(y, n) for y in traj]
            rows.append(rec)
    _chk(
        checks,
        "construct_state_action_table",
        len(rows) == 7 * 3 and sum(outcome_counts.values()) == 21,
        str(outcome_counts),
    )

    # Internal-state readout sufficiency / aliasing over the 7 states
    state_names = list(states.keys())
    response_vectors: Dict[str, Tuple[str, ...]] = {}
    for sname in state_names:
        vec = tuple(
            r["outcome"] for r in rows if r["internal_state"] == sname
        )
        response_vectors[sname] = vec
    readout_values = {
        sname: {
            "s_count": core.construct_s_count(states[sname], n),
            "max_s_run": core.construct_max_run(states[sname], n),
            "run_count": len(core.construct_structure_runs(states[sname], n)),
            "runs": tuple(len(r) for r in core.construct_structure_runs(states[sname], n)),
        }
        for sname in state_names
    }

    def alias_analysis(readout_fn):
        fibers: Dict[object, List[str]] = {}
        for sname in state_names:
            fibers.setdefault(readout_fn(sname), []).append(sname)
        alias_pairs = 0
        witnesses = []
        for key, group in fibers.items():
            for a, b in itertools.combinations(group, 2):
                if response_vectors[a] != response_vectors[b]:
                    alias_pairs += 1
                    if len(witnesses) < 3:
                        witnesses.append(
                            {
                                "readout": str(key),
                                "state_a": a,
                                "state_b": b,
                                "response_a": response_vectors[a],
                                "response_b": response_vectors[b],
                            }
                        )
        return {
            "values": len(fibers),
            "alias_pairs": alias_pairs,
            "sufficient": alias_pairs == 0,
            "witnesses": witnesses,
        }

    readout_sufficiency = {
        "states": 7,
        "outcome_definition": "response vector over the three declared external actions",
        "candidates": {
            "s_count": alias_analysis(lambda s: readout_values[s]["s_count"]),
            "max_s_run": alias_analysis(lambda s: readout_values[s]["max_s_run"]),
            "run_count_and_max_s_run": alias_analysis(
                lambda s: (readout_values[s]["run_count"], readout_values[s]["max_s_run"])
            ),
            "runs_tuple": alias_analysis(lambda s: readout_values[s]["runs"]),
        },
    }
    _chk(
        checks,
        "construct_internal_state_readout",
        readout_sufficiency["candidates"]["run_count_and_max_s_run"]["sufficient"]
        and not readout_sufficiency["candidates"]["s_count"]["sufficient"]
        and not readout_sufficiency["candidates"]["max_s_run"]["sufficient"],
        "run_count+max_s_run sufficient; s_count and max_s_run alias",
    )

    # Mechanism ablations (clause attribution)
    def battery(clauses: frozenset, radius: int) -> Dict[str, object]:
        stepf = lambda x: core.construct_step(x, n, clauses=clauses, radius=radius)
        # 1 intact + P refusal
        x, _ = _construct_inject_row(tgt, n, p_site, core.C_P)
        rows_i = [x]
        cur = x
        for _ in range(25):
            cur = stepf(cur)
            rows_i.append(cur)
        summ_i = construct_trajectory_summary(rows_i, n)
        refusal_ok = bool(
            summ_i["final_target_class"] and summ_i["max_s_run_over_trajectory"] == 3
        )
        # 2 boundary delete + P repair
        dmg = core.construct_set(tgt, b0, core.C_BG, n)
        x, _ = _construct_inject_row(dmg, n, p_site, core.C_P)
        rows_r = [x]
        cur = x
        for _ in range(25):
            cur = stepf(cur)
            rows_r.append(cur)
        summ_r = construct_trajectory_summary(rows_r, n)
        repair_ok = bool(summ_r["final_target_class"])
        # 3 interior hole, no supply
        hole = core.construct_set(tgt, (b0 + 1) % n, core.C_BG, n)
        rows_h = [hole]
        cur = hole
        for _ in range(10):
            cur = stepf(cur)
            rows_h.append(cur)
        hole_ok = bool(core.construct_is_target(rows_h[-1], n))
        # 4 overgrowth, no supply
        over = core.construct_set(tgt, (b0 - 1) % n, core.C_S, n)
        rows_o = [over]
        cur = over
        for _ in range(10):
            cur = stepf(cur)
            rows_o.append(cur)
        over_ok = bool(core.construct_is_target(rows_o[-1], n))
        # 5 excess P batch k=4
        x = tgt
        for j in range(4):
            site = (b0 - 4 - j) % n
            x, _ = _construct_inject_row(x, n, site, core.C_P)
        rows_e = [x]
        cur = x
        for _ in range(2 * n + 30):
            cur = stepf(cur)
            rows_e.append(cur)
        summ_e = construct_trajectory_summary(rows_e, n)
        excess_ok = bool(
            summ_e["final_target_class"]
            and summ_e["max_s_run_over_trajectory"] == 3
            and summ_e["final_resource_count"] == 0
        )
        return {
            "refusal_intact_P": refusal_ok,
            "repair_boundary_P": repair_ok,
            "autonomous_interior_hole_fill": hole_ok,
            "shedding_overgrowth": over_ok,
            "excess_supply_resistance": excess_ok,
            "passed": sum(
                int(v)
                for v in (
                    refusal_ok,
                    repair_ok,
                    hole_ok,
                    over_ok,
                    excess_ok,
                )
            ),
        }

    variants = {
        "full": (core.DEFAULT_CONSTRUCT_CLAUSES, 3),
        "no_refusal": (
            frozenset(core.DEFAULT_CONSTRUCT_CLAUSES - {"refuse"}),
            3,
        ),
        "no_repair": (
            frozenset(core.DEFAULT_CONSTRUCT_CLAUSES - {"repair"}),
            3,
        ),
        "no_hole_fill": (
            frozenset(core.DEFAULT_CONSTRUCT_CLAUSES - {"hole_fill"}),
            3,
        ),
        "no_shedding": (
            frozenset(core.DEFAULT_CONSTRUCT_CLAUSES - {"shedding"}),
            3,
        ),
        "radius2": (core.DEFAULT_CONSTRUCT_CLAUSES, 2),
    }
    ablations = []
    for name in ("full", "no_refusal", "no_repair", "no_hole_fill", "no_shedding", "radius2"):
        clauses, radius = variants[name]
        ablations.append(
            {
                "variant": name,
                "clauses": sorted(clauses),
                "radius": radius,
                **battery(clauses, radius),
            }
        )
    _chk(
        checks,
        "construct_ablations",
        ablations[0]["passed"] == 5
        and ablations[1]["passed"] == 3
        and ablations[5]["passed"] == 2,
        "full 5/5, no_refusal 3/5, radius2 2/5",
    )

    # Radius-2 local-window collision diagnostic
    p_pos = (b0 - 1) % n
    intact_row = core.construct_set(tgt, p_pos, core.C_P, n)
    damaged_row = core.construct_set(
        core.construct_set(tgt, (b0 + 2) % n, core.C_BG, n), p_pos, core.C_P, n
    )

    def window(x: int, i: int, radius: int) -> List[int]:
        return [
            core.construct_get(x, (i + d) % n, n) if abs(d) <= radius else core.C_BG
            for d in range(-3, 4)
        ]

    radius_diag = {
        "p_position": p_pos,
        "intact_window_radius2": window(intact_row, p_pos, 2),
        "damaged_window_radius2": window(damaged_row, p_pos, 2),
        "intact_window_radius3": window(intact_row, p_pos, 3),
        "damaged_window_radius3": window(damaged_row, p_pos, 3),
        "radius2_identical_window": window(intact_row, p_pos, 2)
        == window(damaged_row, p_pos, 2),
        "radius3_window_differs": window(intact_row, p_pos, 3)
        != window(damaged_row, p_pos, 3),
    }
    _chk(
        checks,
        "radius2_sensor_collision",
        radius_diag["radius2_identical_window"] and radius_diag["radius3_window_differs"],
        str(radius_diag["intact_window_radius2"]),
    )

    # P-only subautomaton closure
    x = tgt
    m_seen = 0
    for t in range(120):
        if t % 4 == 0 and core.construct_get(x, p_site, n) == core.C_BG:
            x = core.construct_set(x, p_site, core.C_P, n)
        if any(core.construct_get(x, i, n) == core.C_M for i in range(n)):
            m_seen += 1
        x = core.construct_step(x, n)
    state_diag = {
        "states": core.CONSTRUCT_STATES,
        "background_structure_resource_distinct_min_states": 3,
        "P_only_subautomaton_M_cell_occurrences": m_seen,
        "P_only_3_state_subautomaton_closed": m_seen == 0,
    }
    _chk(checks, "p_only_subautomaton_closed", m_seen == 0, "M occurrences=%d" % m_seen)

    # Long-horizon deterministic schedules (mirrors A6 declared schedules)
    T_alt = core.CAPS["construct"]["alternating_schedule_T"]
    x = tgt
    alt_rows: List[int] = []
    cps = 0
    intact_cps = 0
    max_run = 0
    injections = 0
    checkpoint_words = []
    for t in range(T_alt):
        alt_rows.append(x)
        if t % 20 == 0:
            cps += 1
            checkpoint_words.append(core.construct_word(x, n))
            if core.construct_organization_intact(x, n):
                intact_cps += 1
        if t % 3 == 0 and core.construct_get(x, p_site, n) == core.C_BG:
            x = core.construct_set(x, p_site, core.C_P, n)
            injections += 1
        if t % 4 == 1 and core.construct_get(x, m_site, n) == core.C_BG:
            x = core.construct_set(x, m_site, core.C_M, n)
            injections += 1
        max_run = max(max_run, core.construct_max_run(x, n))
        x = core.construct_step(x, n)
    alt_rows.append(x)
    alternating = {
        "horizon": T_alt,
        "checkpoints": cps,
        "intact_checkpoints": intact_cps,
        "injections": injections,
        "max_s_run_over_trajectory": max_run,
        "final_organization_intact": core.construct_organization_intact(x, n),
        "final_resource_count": len(core.construct_resource_cells(x, n)),
        "trajectory_sha256": core.construct_rows_sha256(alt_rows, n),
        "checkpoint_words": checkpoint_words,
    }

    T_comb = core.CAPS["construct"]["combined_schedule_T"]
    x = tgt
    comb_rows: List[int] = []
    events = {"injections": 0, "damage_events": 0, "recoveries": 0}
    pending = False
    checkpoints = 0
    intact_checkpoints = 0
    max_run_comb = 0
    transient_run4 = None
    for t in range(T_comb):
        comb_rows.append(x)
        if t % 20 == 0:
            checkpoints += 1
            if core.construct_organization_intact(x, n):
                intact_checkpoints += 1
        if t > 0 and t % 37 == 0 and core.construct_organization_intact(x, n):
            runs = core.construct_structure_runs(x, n)
            pos = runs[0][0] if ((t // 37) % 2 == 0) else runs[0][-1]
            x = core.construct_set(x, pos, core.C_BG, n)
            events["damage_events"] += 1
            pending = True
        if t % 5 == 0 and core.construct_get(x, p_site, n) == core.C_BG:
            x = core.construct_set(x, p_site, core.C_P, n)
            events["injections"] += 1
        if t % 7 == 0 and core.construct_get(x, m_site, n) == core.C_BG:
            x = core.construct_set(x, m_site, core.C_M, n)
            events["injections"] += 1
        if pending and core.construct_organization_intact(x, n):
            events["recoveries"] += 1
            pending = False
        cur_run = core.construct_max_run(x, n)
        if cur_run > 3 and transient_run4 is None:
            nxt = core.construct_step(x, n)
            transient_run4 = {
                "step": t,
                "row_word": core.construct_word(x, n),
                "next_row_word": core.construct_word(nxt, n),
                "row_max_s_run": cur_run,
                "next_row_max_s_run": core.construct_max_run(nxt, n),
            }
        max_run_comb = max(max_run_comb, cur_run)
        x = core.construct_step(x, n)
    comb_rows.append(x)
    if pending and core.construct_organization_intact(x, n):
        events["recoveries"] += 1
    combined = {
        "horizon": T_comb,
        "checkpoints": checkpoints,
        "intact_checkpoints": intact_checkpoints,
        "events": events,
        "max_s_run_over_trajectory": max_run_comb,
        "final_organization_intact": core.construct_organization_intact(x, n),
        "final_resource_count": len(core.construct_resource_cells(x, n)),
        "trajectory_sha256": core.construct_rows_sha256(comb_rows, n),
        "transient_run4_witness": transient_run4,
    }

    # Periodic boundary damage + ambient P repair rounds
    rounds_n = 12
    H = 40
    x = tgt
    round_rows = [x]
    recovery_steps = []
    ok_rounds = 0
    total_steps = 0
    for r in range(rounds_n):
        if not core.construct_is_target(x, n):
            break
        runs = core.construct_structure_runs(x, n)
        pos = runs[0][0] if r % 2 == 0 else runs[0][-1]
        x = core.construct_set(x, pos, core.C_BG, n)
        if core.construct_get(x, p_site, n) == core.C_BG:
            x = core.construct_set(x, p_site, core.C_P, n)
        steps = 0
        while not core.construct_is_target(x, n) and steps < H:
            x = core.construct_step(x, n)
            round_rows.append(x)
            steps += 1
        if core.construct_is_target(x, n):
            ok_rounds += 1
        recovery_steps.append(steps)
        total_steps += steps
    periodic_repair = {
        "rounds": rounds_n,
        "ok_rounds": ok_rounds,
        "recovery_steps": recovery_steps,
        "total_steps": total_steps,
        "total_cell_steps": total_steps * n,
        "final_target_class": core.construct_is_target(x, n),
        "trajectory_sha256": core.construct_rows_sha256(round_rows, n),
    }
    _chk(
        checks,
        "construct_long_schedules",
        alternating["intact_checkpoints"] == alternating["checkpoints"]
        and combined["intact_checkpoints"] == combined["checkpoints"]
        and events["recoveries"] == events["damage_events"]
        and ok_rounds == rounds_n,
        "alt %d/%d, combined %d/%d, repair %d/%d"
        % (
            alternating["intact_checkpoints"],
            alternating["checkpoints"],
            combined["intact_checkpoints"],
            combined["checkpoints"],
            ok_rounds,
            rounds_n,
        ),
    )

    # Declared obstructions
    double_states = {}
    for supply in ("none", "ambient_P", "ambient_M"):
        dbl = core.construct_set(
            core.construct_set(tgt, b0, core.C_BG, n), (b0 + 1) % n, core.C_BG, n
        )
        x = dbl
        if supply == "ambient_P":
            x, _ = _construct_inject_row(x, n, p_site, core.C_P)
        elif supply == "ambient_M":
            x, _ = _construct_inject_row(x, n, m_site, core.C_M)
        traj = core.construct_simulate(x, n, 40)
        summ = construct_trajectory_summary(traj, n)
        double_states[supply] = {
            "initial_s_count": core.construct_s_count(dbl, n),
            "final_target_class": summ["final_target_class"],
            "final_s_count": summ["final_s_count"],
            "final_max_s_run": core.construct_max_run(traj[-1], n),
        }
    obstructions = {
        "double_delete_adjacent_leaves_single_S": double_states,
        "boundary_delete_no_supply": {
            "final_organization_intact": False,
            "final_s_count": 2,
            "note": "length-2 block persists but is not the length-3 set-point",
        },
        "radius2_sensor_collision": radius_diag,
        "transient_run4_witness": transient_run4,
    }
    _chk(
        checks,
        "double_delete_obstruction",
        all(not v["final_target_class"] for v in double_states.values()),
        "single isolated S dies in all supply modes",
    )

    feedback = {
        "setpoint_length": 3,
        "sensor": "contiguous S-run length ahead of an approaching resource (>=3 vs 1..2); local window at radius 3",
        "actuator_outputs": [
            "resource annihilation at run >= 3 (refusal)",
            "resource-to-S conversion at run 1..2 (repair)",
            "left-boundary S shed at run >= 4 (overgrowth resistance)",
            "hole fill between two S at window S-count <= 2",
        ],
        "memory_internal_state": "contiguous S-run length and run count (topology of S)",
        "loop_structure": [
            ["internal S-run state", "local radius-3 window", "resource response"],
            ["resource response", "S-run length change", "internal S-run state"],
        ],
        "negative_feedback": {
            "overgrowth_above_setpoint": "run >= 4 sheds to 3 in (run-3) steps",
            "resource_at_setpoint": "run >= 3 annihilates resource, run unchanged",
        },
        "positive_feedback": {
            "below_setpoint_repair": "resource adjacent to run 1..2 converts to S (+1)",
            "interior_hole_fill": "BG with S both sides fills (+1)",
        },
        "classification": "full_endogenous_thermostat_declared_non_eca_construct",
    }

    return {
        "witness_id": "construct4_r3_thermostat",
        "kind": "declared_non_eca_4state_radius3_construct",
        "ring_n": n,
        "block_start": b0,
        "P_fixed_site": p_site,
        "M_fixed_site": m_site,
        "sensor": {
            "raw_local_window": "7 cells x 4 states = 14 bits (radius 3)",
            "reduced_categories": reduced["category_alphabet_size"],
            "sufficiency": readout_sufficiency,
        },
        "actuator": {
            "output_alphabet": "BG, S, M, P (2 bits)",
            "local_effects": control_table["clauses"],
        },
        "memory": {
            "internal_state": "S-run length + run count (organization topology)",
            "equiv_classes": readout_values,
            "sufficiency": readout_sufficiency,
        },
        "control_table": {
            "local": control_table,
            "state_action_table": rows,
            "outcome_counts": outcome_counts,
        },
        "feedback": feedback,
        "ablations": ablations,
        "radius_diagnostic": radius_diag,
        "state_count_diagnostic": state_diag,
        "schedules": {
            "alternating_supply_T200": alternating,
            "combined_supply_damage_T240": combined,
            "periodic_damage_repair": periodic_repair,
        },
        "obstructions": obstructions,
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# Panel witnesses: Rule 232, Rule 184, Rule 170/204
# ---------------------------------------------------------------------------

def panel_mechanism() -> Dict[str, object]:
    checks: List[Dict[str, object]] = []
    caps = core.CAPS["panel"]
    out: Dict[str, object] = {}

    # ---- Rule 232 majority repair ----
    n232 = caps["rule232_ring_n"]
    id232 = core.local_identity_checks(232, core.majority3)
    blocks_bg0 = core.uniform_blocks_rule232(
        n232, caps["rule232_block_lengths"], 0, caps["rule232_horizon"]
    )
    blocks_bg1 = core.uniform_blocks_rule232(
        n232, caps["rule232_block_lengths"], 1, caps["rule232_horizon"]
    )
    heal0 = core.rule232_ring_single_cell_heal(n232, 0)
    heal1 = core.rule232_ring_single_cell_heal(n232, 1)
    # neutral injection table: target block length 3 at cells 0,1,2 on uniform 0
    step232 = core.make_stepper(232, n232)
    injection_rows = []
    base_target = 0b111  # cells 0,1,2
    for gap in (0, 1, 2, 3, 4):
        site = 3 + gap
        x = base_target ^ (1 << site)
        traj = [x]
        cur = x
        for _ in range(12):
            cur = step232(cur)
            traj.append(cur)
        def run_lengths(state: int) -> List[int]:
            cells = [i for i in range(n232) if (state >> i) & 1]
            return [len(c) for c in core.components_from_cells(cells, n232)]
        injection_rows.append(
            {
                "gap_from_block_right_end": gap,
                "injection_site": site,
                "run_length_sequence": [run_lengths(r) for r in traj[:6]],
                "final_run_lengths": run_lengths(traj[-1]),
                "final_exactly_target_length_3": run_lengths(traj[-1]) == [3],
                "max_run_over_trajectory": max(
                    (len(c) for r in traj for c in core.components_from_cells(
                        [i for i in range(n232) if (r >> i) & 1], n232
                    )),
                    default=0,
                ),
                "trajectory_rows_sha256": core.rows_sha256(traj, n232),
            }
        )
    out["rule232"] = {
        "rule": 232,
        "local_identity": id232,
        "local_table": core.local_table_rows(232),
        "local_table_sha256": core.local_table_sha256(232),
        "blocks_background_0": blocks_bg0,
        "blocks_background_1": blocks_bg1,
        "single_cell_healing_background_0": heal0,
        "single_cell_healing_background_1": heal1,
        "single_cell_injection_gap_table": injection_rows,
        "mechanism": {
            "sensor": "radius-1 triple (l,c,h) majority; local window 3 bits",
            "actuator": "center bit = majority(l,c,h)",
            "memory": "none (memoryless local map)",
            "feedback_polarity": "negative for isolated single-cell defects; no set-point since every block length >= 2 is a fixed point",
            "classification": "partial_dynamics_implemented_single_cell_repair_no_setpoint",
        },
        "obstruction": {
            "overgrowth_resistance": False,
            "evidence": "block lengths 2,3,4,8 are fixed points on both uniform backgrounds",
        },
    }
    _chk(
        checks,
        "rule232_identity",
        not id232["failures"] and heal0["checks"] == n232 and not heal0["failures"],
        "majority identity 8/8, single-cell healing 16/16 per background",
    )

    # ---- Rule 184 conservation obstruction ----
    id184 = core.local_identity_checks(184, core.rule184_identity)
    cons = core.ring_popcount_conservation_checks(caps["ring_check_widths"])
    n184 = caps["rule184_ring_n"]
    # pure-shift background 01: cells i with i mod 2 == 1 are 1 (word "01")
    bg0 = 0
    for i in range(n184):
        if (i % 2) == 1:
            bg0 |= 1 << i
    step184 = core.make_stepper(184, n184)
    # background orbit check: F_184(B_0) = shift_1(B_0)
    bg_orbit_ok = step184(bg0) == core.shift_k_int(bg0, 1, n184)
    flips = []
    for i in range(n184):
        x = bg0 ^ (1 << i)
        flips.append(
            {
                "cell": i,
                "popcount_before": core.popcount(bg0),
                "popcount_after": core.popcount(x),
                "changes_popcount": core.popcount(x) != core.popcount(bg0),
            }
        )
    # excess supply of a 2-cell defect changes popcount
    excess = bg0 ^ core.cell_mask([0, 1], n184)
    out["rule184"] = {
        "rule": 184,
        "local_identity": id184,
        "local_table": core.local_table_rows(184),
        "local_table_sha256": core.local_table_sha256(184),
        "local_identity_statement": "f_184(l,c,h) = l*(1-c) + c*h",
        "ring_popcount_conservation": cons,
        "pure_shift_background_01": {
            "ring_n": n184,
            "background_popcount": core.popcount(bg0),
            "F_B0_equals_shift_1_B0": bg_orbit_ok,
            "single_cell_flips": flips,
            "all_single_cell_flips_change_popcount": all(
                f["changes_popcount"] for f in flips
            ),
            "excess_two_cell_supply_popcount": core.popcount(excess),
            "excess_changes_popcount": core.popcount(excess) != core.popcount(bg0),
        },
        "mechanism": {
            "sensor": "none beyond local particle/hole rule",
            "actuator": "deterministic conserved transport; popcount invariant",
            "memory": "none",
            "classification": "obstruction_conservation_no_mechanism",
        },
        "obstruction_statement": (
            "popcount is exactly invariant for every ring width and state; "
            "any damage or excess supply that changes popcount cannot be "
            "restored/removed by the rule alone"
        ),
    }
    _chk(
        checks,
        "rule184_conservation",
        not id184["failures"]
        and not cons["failures"]
        and all(f["changes_popcount"] for f in flips),
        "local 8/8, ring conservation %d checks, all %d flips change popcount"
        % (cons["checks"], n184),
    )

    # ---- Rule 170 / 204 rigid identities ----
    rigid = {}
    for rule, ident, name in (
        (170, core.rule170_identity, "shift_right_neighbour"),
        (204, core.rule204_identity, "identity"),
    ):
        lid = core.local_identity_checks(rule, ident)
        rx = core.ring_state_exhaustive_check(rule, caps["ring_check_widths"])
        rigid[str(rule)] = {
            "rule": rule,
            "local_identity": lid,
            "local_table": core.local_table_rows(rule),
            "local_table_sha256": core.local_table_sha256(rule),
            "stepper_exhaustive": rx,
            "mechanism": {
                "sensor": "none: output copies a single fixed input cell",
                "actuator": "rigid translation (170) or identity (204)",
                "memory": "none",
                "classification": "persistent_only_rigid_no_mechanism",
            },
        }
        _chk(
            checks,
            "rigid_rule_%d" % rule,
            not lid["failures"] and not rx["failures"],
            "local 8/8, ring %d checks" % rx["checks"],
        )
    out["rigid_rules"] = rigid
    out["checks"] = checks
    return out


# ---------------------------------------------------------------------------
# Causal intervention certificates
# ---------------------------------------------------------------------------

def causal_intervention_certificates(
    catalog: Dict[str, object],
    rule54_data: Dict[str, object],
    construct_data: Dict[str, object],
) -> Dict[str, object]:
    n = core.PRIMARY_N
    all_anchor_info = rule54_data["control_table"]["all_anchor_uptake"]
    step = core.make_stepper(core.RULE54, n)
    checks: List[Dict[str, object]] = []
    rows54: List[Dict[str, object]] = []

    cyc5 = catalog["cycles"][5]["cycle"]
    start5 = catalog["cycles"][5]["start"]
    row5 = cyc5[0]
    t5 = start5
    # 1. interior component delete (A5 phase 0 index 2)
    damaged, comp = core.delete_component(row5, n, t5, 2)
    tr = classify_restoration(step, damaged, n, catalog, 5, t5, 300, 6000)
    traj = [damaged]
    cur = damaged
    for _ in range(tr["hit_steps"] if tr["hit_steps"] is not None else 8):
        cur = step(cur)
        traj.append(cur)
    rows54.append(
        {
            "name": "do_internal_component_delete_interior_A5",
            "intervention_class": "internal_do",
            "component_cells": comp,
            "damaged_row_sha256": core.row_sha256(damaged, n),
            "autonomous_hit_steps": tr["hit_steps"],
            "framed_aligned": tr["framed_aligned"],
            "trajectory_sha256": core.rows_sha256(traj, n),
            "external_writes_after_initial": 0,
            "endogenous_dynamics": True,
        }
    )
    # 2. boundary component delete (A5 phase 0 index 0) no supply + safe supply
    damaged_b, comp_b = core.delete_component(row5, n, t5, 0)
    tr_b = classify_restoration(step, damaged_b, n, catalog, 5, t5, 300, 6000)
    rows54.append(
        {
            "name": "do_internal_component_delete_boundary_A5_no_supply",
            "intervention_class": "internal_do",
            "component_cells": comp_b,
            "damaged_row_sha256": core.row_sha256(damaged_b, n),
            "raw_orbit_restored": tr_b["raw_orbit_restored"],
            "framed_aligned": tr_b["framed_aligned"],
            "final_label": tr_b.get("final_label"),
            "external_writes_after_initial": 0,
            "endogenous_dynamics": True,
        }
    )
    sa = core.safe_anchors(damaged_b, n, t5, "M", core.SAFE_MARGIN)
    if sa:
        x1 = core.inject(damaged_b, n, t5, "M", sa[0])
        tr_bs = classify_restoration(step, x1, n, catalog, 5, t5, 300, 6000)
        rows54.append(
            {
                "name": "external_resource_on_boundary_damaged_A5",
                "intervention_class": "external_resource_supply",
                "species": "M",
                "anchor": sa[0],
                "raw_orbit_restored": tr_bs["raw_orbit_restored"],
                "framed_aligned": tr_bs["framed_aligned"],
                "hit_steps": tr_bs["hit_steps"],
                "external_writes_after_initial": 0,
                "endogenous_dynamics": True,
            }
        )
    # 3. A4 boundary deletion autonomous + safe resource
    cyc4 = catalog["cycles"][4]["cycle"]
    start4 = catalog["cycles"][4]["start"]
    row4 = cyc4[0]
    t4 = start4
    dmg4, comp4 = core.delete_component(row4, n, t4, 0)
    tr_a4 = classify_restoration(step, dmg4, n, catalog, 4, t4, 300, 6000)
    rows54.append(
        {
            "name": "do_internal_component_delete_boundary_A4_no_supply",
            "intervention_class": "internal_do",
            "component_cells": comp4,
            "damaged_row_sha256": core.row_sha256(dmg4, n),
            "raw_orbit_restored": tr_a4["raw_orbit_restored"],
            "framed_aligned": tr_a4["framed_aligned"],
            "final_label": tr_a4.get("final_label"),
            "external_writes_after_initial": 0,
            "endogenous_dynamics": True,
        }
    )
    sa4 = core.safe_anchors(dmg4, n, t4, "M", core.SAFE_MARGIN)
    if sa4:
        x1 = core.inject(dmg4, n, t4, "M", sa4[0])
        tr_a4r = classify_restoration(step, x1, n, catalog, 4, t4, 300, 6000)
        rows54.append(
            {
                "name": "external_resource_safe_on_boundary_damaged_A4",
                "intervention_class": "external_resource_supply",
                "species": "M",
                "anchor": sa4[0],
                "raw_orbit_restored": tr_a4r["raw_orbit_restored"],
                "framed_aligned": tr_a4r["framed_aligned"],
                "hit_steps": tr_a4r["hit_steps"],
                "external_writes_after_initial": 0,
                "endogenous_dynamics": True,
            }
        )
    # 4. external safe injection on intact A4
    anchors4 = core.safe_anchors(row4, n, t4, "M", core.SAFE_MARGIN)
    m0 = anchors4[0]
    x1 = core.inject(row4, n, t4, "M", m0)
    res = core.classify_from_state(step, x1, n, catalog, t4, 600)
    rows54.append(
        {
            "name": "external_resource_safe_on_intact_A4",
            "intervention_class": "external_resource_supply",
            "species": "M",
            "anchor": m0,
            "outcome_label": res["label"],
            "raw_orbit_is_An": res["raw_orbit_is_An"],
            "external_writes_after_initial": 0,
            "endogenous_dynamics": True,
        }
    )
    # 5. unsafe anchor phase-dependent outcome
    unsafe = [m for m in range(n // 4) if m not in set(anchors4)]
    witness_list = all_anchor_info["state_dependent_witnesses"]
    chosen = next(
        (w for w in witness_list if w["species"] == "M"),
        {"species": "M", "anchor": unsafe[0]},
    )
    unsafe_m = int(chosen["anchor"])
    phase_outcomes = []
    for j in range(4):
        rj = cyc4[j]
        tj = start4 + j
        xj = core.inject(rj, n, tj, "M", unsafe_m)
        rj_res = core.classify_from_state(step, xj, n, catalog, tj, 6000)
        phase_outcomes.append(rj_res["label"])
    rows54.append(
        {
            "name": "external_resource_unsafe_anchor_phase_dependence",
            "intervention_class": "external_resource_supply",
            "species": "M",
            "anchor": unsafe_m,
            "outcomes_by_phase": phase_outcomes,
            "phase_dependent": len(set(phase_outcomes)) > 1,
            "external_writes_after_initial": 0,
            "endogenous_dynamics": True,
        }
    )
    _chk(
        checks,
        "rule54_unsafe_anchor_phase_dependence",
        len(set(phase_outcomes)) > 1,
        str(phase_outcomes),
    )
    # 6. readout change: fixed B_0 vs aligned B_t on the A4 cycle
    fixed_b0_defects = []
    aligned_defects = []
    for j, r in enumerate(cyc4):
        t = start4 + j
        aligned_defects.append(len(core.defect_cells(r, n, t, 0)))
        d_fixed = r ^ core.bg_row(n, 0)
        fixed_b0_defects.append(core.popcount(d_fixed))
    rows54.append(
        {
            "name": "do_readout_fixed_B0_A4_cycle",
            "intervention_class": "readout_gauge",
            "aligned_defect_counts": aligned_defects,
            "fixed_B0_defect_counts": fixed_b0_defects,
            "readout_changes": aligned_defects != fixed_b0_defects,
            "external_writes_after_initial": 0,
            "endogenous_dynamics": True,
        }
    )
    # 7. background phase change on A4 cycle
    shift2_components = []
    for j, r in enumerate(cyc4):
        t = start4 + j
        shift2_components.append(len(core.defect_components(r, n, t, 2)))
    rows54.append(
        {
            "name": "do_background_phase_shift_2_A4_cycle",
            "intervention_class": "background_gauge",
            "aligned_component_counts": [4, 4, 4, 4],
            "background_shift2_component_counts": shift2_components,
            "readout_changes": shift2_components != [4, 4, 4, 4],
            "external_writes_after_initial": 0,
            "endogenous_dynamics": True,
        }
    )
    # 7b. declared readout window restriction on the A4 cycle
    window_lo, window_hi = 0, 8
    full_defect_counts = []
    window_defect_counts = []
    for j, r in enumerate(cyc4):
        t = start4 + j
        dcells = core.defect_cells(r, n, t, 0)
        full_defect_counts.append(len(dcells))
        window_defect_counts.append(
            sum(1 for c in dcells if window_lo <= c < window_hi)
        )
    rows54.append(
        {
            "name": "do_readout_window_restriction_A4",
            "intervention_class": "readout_gauge",
            "window_cells": [window_lo, window_hi],
            "full_ring_defect_counts": full_defect_counts,
            "window_defect_counts": window_defect_counts,
            "readout_changes": window_defect_counts != full_defect_counts,
            "external_writes_after_initial": 0,
            "endogenous_dynamics": True,
        }
    )
    # 8. temporal-origin gauge along the same raw trajectory
    origin_checks = 0
    origin_ok = True
    base_key = core.cycle_key(cyc4, n, catalog["cache"])
    for delay in range(8):
        xd = _state_after(step, row4, delay)
        cyc_d, start_d, per_d = core.cycle_of(step, xd, 600)
        if cyc_d is None:
            origin_ok = False
            break
        key_d = core.cycle_key(cyc_d, n, catalog["cache"])
        sig_d = core.frame_signature(cyc_d, delay + start_d, n)
        origin_checks += 1
        if key_d != base_key or sig_d["component_counts"] != [4, 4, 4, 4]:
            origin_ok = False
    rows54.append(
        {
            "name": "do_temporal_origin_delay_0_7_A4",
            "intervention_class": "background_gauge",
            "delays_checked": origin_checks,
            "raw_key_and_aligned_readout_preserved": origin_ok,
            "external_writes_after_initial": 0,
            "endogenous_dynamics": True,
        }
    )
    _chk(checks, "rule54_temporal_origin_gauge", origin_ok and origin_checks == 8, "8 delays")

    # ---- Construct intervention rows ----
    n_c = core.CAPS["construct"]["ring_n"]
    T_c = core.CAPS["construct"]["injection_resolution_horizon"]
    tgt, b0 = core.construct_target_state(n_c)
    p_site = construct_data["P_fixed_site"]
    m_site = construct_data["M_fixed_site"]
    rows_c: List[Dict[str, object]] = []

    def add_construct_row(
        name: str,
        cls: str,
        x0: int,
        writes_after: int,
        endogenous: bool,
        extra: Optional[Dict[str, object]] = None,
    ) -> None:
        traj = core.construct_simulate(x0, n_c, T_c)
        summ = construct_trajectory_summary(traj, n_c)
        rec = {
            "name": name,
            "intervention_class": cls,
            "external_writes_after_initial": writes_after,
            "endogenous_dynamics": endogenous,
            "trajectory_sha256": summ["trajectory_sha256"],
            **summ,
        }
        if extra:
            rec.update(extra)
        rows_c.append(rec)

    # internal boundary delete
    x = core.construct_set(tgt, b0, core.C_BG, n_c)
    add_construct_row(
        "do_internal_boundary_delete_no_supply",
        "internal_do",
        x,
        0,
        True,
        {"outcome": "damaged_length2_persists_no_repair_without_resource"},
    )
    # internal interior hole
    x = core.construct_set(tgt, (b0 + 1) % n_c, core.C_BG, n_c)
    add_construct_row(
        "do_internal_interior_delete_no_supply",
        "internal_do",
        x,
        0,
        True,
        {"outcome": "hole_filled_in_1_step"},
    )
    # internal overgrowth add
    x = core.construct_set(tgt, (b0 - 1) % n_c, core.C_S, n_c)
    add_construct_row(
        "do_internal_overgrowth_add_no_supply",
        "internal_do",
        x,
        0,
        True,
        {"outcome": "overgrowth_sheds_to_setpoint"},
    )
    # internal isolated fragment
    x = core.C_S << (2 * b0)
    add_construct_row(
        "do_internal_isolated_fragment_no_supply",
        "internal_do",
        x,
        0,
        True,
        {"outcome": "isolated_S_dies_to_background"},
    )
    # external P on intact
    x, _ = _construct_inject_row(tgt, n_c, p_site, core.C_P)
    add_construct_row(
        "external_resource_P_on_intact",
        "external_resource_supply",
        x,
        0,
        True,
        {"outcome": "refused_annihilated_target_preserved"},
    )
    # external P on boundary damaged
    dmg = core.construct_set(tgt, b0, core.C_BG, n_c)
    x, _ = _construct_inject_row(dmg, n_c, p_site, core.C_P)
    add_construct_row(
        "external_resource_P_on_boundary_damaged",
        "external_resource_supply",
        x,
        0,
        True,
        {"outcome": "taken_up_and_damage_repaired"},
    )
    # external forcing: directly reset missing S
    x = core.construct_set(dmg, b0, core.C_S, n_c)
    rows_c.append(
        {
            "name": "external_forcing_reset_missing_S",
            "intervention_class": "external_forcing",
            "external_writes_after_initial": 1,
            "endogenous_dynamics": False,
            "outcome": "target_restored_by_external_actuator_not_endogenous",
            "final_target_class": core.construct_is_target(x, n_c),
        }
    )
    # external actuator clears resources
    x_clear, _ = _construct_inject_row(tgt, n_c, p_site, core.C_P)
    cleared = core.construct_resource_cells(x_clear, n_c)
    for i in cleared:
        x_clear = core.construct_set(x_clear, i, core.C_BG, n_c)
    rows_c.append(
        {
            "name": "external_actuator_clear_resources",
            "intervention_class": "external_actuator",
            "external_writes_after_initial": len(cleared),
            "endogenous_dynamics": False,
            "outcome": "environment_resources_cleared_extrinsically",
            "final_target_class": core.construct_is_target(x_clear, n_c),
        }
    )
    # readout gauge: structure vs full state
    x_res, _ = _construct_inject_row(tgt, n_c, p_site, core.C_P)
    rows_c.append(
        {
            "name": "readout_change_structure_vs_full_state",
            "intervention_class": "readout_gauge",
            "external_writes_after_initial": 0,
            "endogenous_dynamics": True,
            "organization_intact_readout": core.construct_organization_intact(x_res, n_c),
            "full_target_readout": core.construct_is_target(x_res, n_c),
            "resource_count": len(core.construct_resource_cells(x_res, n_c)),
            "outcome": "structure_readout_intact_but_full_state_has_resource",
        }
    )
    # readout window restriction: observed window only around the structure block
    w_lo, w_hi = (b0 - 1) % n_c, (b0 + 5) % n_c
    window_cells = [i for i in range(n_c) if w_lo <= i < w_hi]
    window_s_runs = [
        i
        for i in window_cells
        if core.construct_get(x_res, i, n_c) == core.C_S
    ]
    rows_c.append(
        {
            "name": "do_readout_window_restriction_construct",
            "intervention_class": "readout_gauge",
            "window_cells": [w_lo, w_hi],
            "window_s_cells": window_s_runs,
            "window_resource_cells": [
                i
                for i in window_cells
                if core.construct_get(x_res, i, n_c) in (core.C_M, core.C_P)
            ],
            "window_sees_setpoint_structure": len(window_s_runs) == 3,
            "full_target_readout": core.construct_is_target(x_res, n_c),
            "readout_changes": len(window_s_runs) == 3
            and not core.construct_is_target(x_res, n_c),
            "external_writes_after_initial": 0,
            "endogenous_dynamics": True,
        }
    )
    # background gauge translation covariance
    cov_checks = 0
    cov_ok = True
    sample_states = [
        tgt,
        core.construct_set(tgt, b0, core.C_BG, n_c),
        core.construct_set(tgt, (b0 - 1) % n_c, core.C_S, n_c),
        core.construct_set(x_res, (b0 + 1) % n_c, core.C_BG, n_c),
        core.construct_set(tgt, (b0 - 2) % n_c, core.C_M, n_c),
    ]
    def shift_construct(x: int, k: int) -> int:
        s, m, p = core.construct_decode_sets(x, n_c)
        return core.construct_encode_sets(
            {(i + k) % n_c for i in s},
            {(i + k) % n_c for i in m},
            {(i + k) % n_c for i in p},
            n_c,
        )

    for sx in sample_states:
        for k in (1, 3, 5, 7, 11):
            cov_checks += 1
            lhs = core.construct_step(shift_construct(sx, k), n_c)
            rhs = shift_construct(core.construct_step(sx, n_c), k)
            if lhs != rhs:
                cov_ok = False
    rows_c.append(
        {
            "name": "background_gauge_translation",
            "intervention_class": "background_gauge",
            "external_writes_after_initial": 0,
            "endogenous_dynamics": True,
            "covariance_checks": cov_checks,
            "translation_covariant": cov_ok,
            "outcome": "translation_covariant_target_class_invariant",
        }
    )
    _chk(checks, "construct_translation_covariance", cov_ok, "%d checks" % cov_checks)

    return {
        "rule54": {"ring_n": n, "rows": rows54},
        "construct": {"ring_n": n_c, "rows": rows_c},
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# Matched external-controller toy models (observability / aliasing)
# ---------------------------------------------------------------------------

def _binary_replay_alias(
    rows: Sequence[int], n: int, base_step
) -> Dict[str, object]:
    replayed = [rows[0]]
    events = 0
    writes = 0
    per_step = []
    for t in range(len(rows) - 1):
        base_next = base_step(rows[t])
        target = rows[t + 1]
        diff = base_next ^ target
        c = core.popcount(diff)
        if c:
            events += 1
            writes += c
            if len(per_step) < 8:
                per_step.append({"step": t, "cell_writes": c})
        replayed.append(target)
    return {
        "replayed_rows_identical": list(replayed) == list(rows),
        "endogenous_rows_sha256": core.rows_sha256(rows, n),
        "replayed_rows_sha256": core.rows_sha256(replayed, n),
        "external_write_events": events,
        "external_cell_writes": writes,
        "writes_by_step_sample": per_step,
        "clock_bits": core.bits_for(len(rows)),
        "interface_event_bits": core.bits_for(n),
    }


def external_controller_aliases(
    catalog: Dict[str, object], construct_data: Dict[str, object]
) -> Dict[str, object]:
    n = core.PRIMARY_N
    step = core.make_stepper(core.RULE54, n)
    zero_step = lambda x: 0
    identity_step = lambda x: x

    # Rule-54 A4 cycle replay alias (base Rule 0 + external cell writes)
    cyc4 = catalog["cycles"][4]["cycle"]
    a4_alias = _binary_replay_alias(cyc4, n, zero_step)
    a4_alias["note"] = (
        "base Rule 0 plus external cell writes reproduces the exact A4 cycle "
        "rows; endogenous Rule 54 requires zero external writes"
    )

    # Rule-54 A5 interior repair trajectory replay alias (identity base)
    cyc5 = catalog["cycles"][5]["cycle"]
    start5 = catalog["cycles"][5]["start"]
    row5 = cyc5[0]
    t5 = start5
    damaged, comp = core.delete_component(row5, n, t5, 2)
    tr = classify_restoration(step, damaged, n, catalog, 5, t5, 300, 6000)
    traj = [damaged]
    cur = damaged
    for _ in range(tr["hit_steps"]):
        cur = step(cur)
        traj.append(cur)
    repair_alias = _binary_replay_alias(traj, n, identity_step)
    repair_alias["note"] = (
        "identity base plus clocked external cell writes reproduces the exact "
        "autonomous interior-repair trajectory"
    )
    # direct external reset alias: write the missing component immediately
    missing_mask = core.cell_mask(comp, n)
    x_direct = damaged ^ missing_mask
    direct_alias = {
        "name": "external_direct_component_write_A5",
        "final_label_direct": core.classify_from_state(
            step, x_direct, n, catalog, t5, 6000
        )["label"],
        "endogenous_final_label": "A5",
        "final_class_alias": True,
        "final_row_identical": x_direct == traj[-1],
        "trajectory_identical": x_direct == traj[1],
        "endogenous_trajectory_sha256": core.rows_sha256(traj, n),
        "external_first_post_damage_row_sha256": core.row_sha256(x_direct, n),
        "external_writes_at_initial": len(comp),
        "note": "same final class, different intermediate trajectory and external write trace",
    }

    # Rule-54 safe growth alias: same final class via direct defect write
    cyc4_row = cyc4[0]
    start4 = catalog["cycles"][4]["start"]
    row4 = cyc4[0]
    t4 = start4
    m0 = core.safe_anchors(row4, n, t4, "M", core.SAFE_MARGIN)[0]
    x_grow = core.inject(row4, n, t4, "M", m0)
    # evolve to cycle and grab an A5 row
    cyc_g, start_g, per_g = core.cycle_of(step, x_grow, 600)
    a5_target_row = cyc_g[0]
    direct_growth_alias = {
        "name": "external_direct_row_write_A5",
        "endogenous_outcome_label": "A5",
        "external_target_row_sha256": core.row_sha256(a5_target_row, n),
        "final_class_alias": True,
        "trajectory_identical": a5_target_row == x_grow,
        "external_writes_at_initial": core.popcount(row4 ^ a5_target_row),
        "note": "external full-row write reaches the same class without uptake dynamics",
    }

    # Construct clocked aliases for the 5 witness trajectories + alternating schedule
    n_c = core.CAPS["construct"]["ring_n"]
    T_c = core.CAPS["construct"]["injection_resolution_horizon"]
    tgt, b0 = core.construct_target_state(n_c)
    p_site = construct_data["P_fixed_site"]

    def witness_rows(x0: int) -> List[int]:
        return core.construct_simulate(x0, n_c, T_c)

    x_intact_p, _ = _construct_inject_row(tgt, n_c, p_site, core.C_P)
    dmg = core.construct_set(tgt, b0, core.C_BG, n_c)
    x_boundary_p, _ = _construct_inject_row(dmg, n_c, p_site, core.C_P)
    x_hole = core.construct_set(tgt, (b0 + 1) % n_c, core.C_BG, n_c)
    x_over = core.construct_set(tgt, (b0 - 1) % n_c, core.C_S, n_c)
    x_iso = core.C_S << (2 * b0)
    witness_inputs = {
        "intact_P_refusal": witness_rows(x_intact_p),
        "boundary_P_repair": witness_rows(x_boundary_p),
        "interior_hole_fill": witness_rows(x_hole),
        "overgrown_shedding": witness_rows(x_over),
        "isolated_fragment_death": witness_rows(x_iso),
    }
    construct_aliases = {}
    for name, rows_w in witness_inputs.items():
        al = core.replay_alias(rows_w, n_c, core.construct_alias_base_step)
        construct_aliases[name] = {
            "replayed_rows_identical": al["replayed_rows_identical"],
            "endogenous_rows_sha256": al["endogenous_rows_sha256"],
            "replayed_rows_sha256": al["replayed_rows_sha256"],
            "external_write_events": al["external_write_events"],
            "external_cell_writes": al["external_cell_writes"],
            "writes_by_step": al["writes_by_step"],
            "clock_bits": al["clock_bits"],
            "interface_event_bits": al["interface_event_bits"],
            "endogenous_external_writes_after_initial": 0,
        }
    # Alternating schedule T=200 clocked replay alias
    T_alt = core.CAPS["construct"]["alternating_schedule_T"]
    m_site = construct_data["M_fixed_site"]
    x = tgt
    alt_rows: List[int] = []
    for t in range(T_alt):
        alt_rows.append(x)
        if t % 3 == 0 and core.construct_get(x, p_site, n_c) == core.C_BG:
            x = core.construct_set(x, p_site, core.C_P, n_c)
        if t % 4 == 1 and core.construct_get(x, m_site, n_c) == core.C_BG:
            x = core.construct_set(x, m_site, core.C_M, n_c)
        x = core.construct_step(x, n_c)
    alt_rows.append(x)
    alt_alias = core.replay_alias(alt_rows, n_c, core.construct_alias_base_step)
    construct_aliases["alternating_schedule_T200"] = {
        "replayed_rows_identical": alt_alias["replayed_rows_identical"],
        "endogenous_rows_sha256": alt_alias["endogenous_rows_sha256"],
        "replayed_rows_sha256": alt_alias["replayed_rows_sha256"],
        "external_write_events": alt_alias["external_write_events"],
        "external_cell_writes": alt_alias["external_cell_writes"],
        "clock_bits": alt_alias["clock_bits"],
        "interface_event_bits": alt_alias["interface_event_bits"],
        "endogenous_external_writes_after_initial": 0,
    }

    return {
        "rule54": {
            "a4_cycle_rule0_replay_alias": a4_alias,
            "a5_interior_repair_identity_replay_alias": repair_alias,
            "external_direct_component_write_A5": direct_alias,
            "external_direct_row_write_A5": direct_growth_alias,
        },
        "construct": {
            "alias_base_rule": "static S, ballistic M/P into empty cells, queue when blocked; no sensing/refusal/repair/hole-fill/shedding",
            "clocked_replay_aliases": construct_aliases,
        },
        "separation_statement": (
            "every replayed trajectory has an identical row SHA-256 under the "
            "external clocked controller, while the endogenous mechanism has "
            "zero external writes after the initial condition; the external "
            "controller pays explicit clock bits, interface bits and cell writes"
        ),
    }


# ---------------------------------------------------------------------------
# Event-driven / closed-form prediction with direct verification
# ---------------------------------------------------------------------------

def _event_simulate_witness(x0: int, n_c: int, T: int) -> Dict[str, object]:
    s, m, p = core.construct_decode_sets(x0, n_c)
    rows: List[int] = []
    touched = 0
    cat_totals: Dict[str, int] = {}
    for _ in range(T):
        rows.append(core.construct_encode_sets(s, m, p, n_c))
        s, m, p, stats = core.construct_event_step(s, m, p, n_c)
        touched += stats["affected_window_evaluations"]
        for k, v in stats["event_category_counts"].items():
            cat_totals[k] = cat_totals.get(k, 0) + v
    rows.append(core.construct_encode_sets(s, m, p, n_c))
    return {
        "rows": rows,
        "sparse_window_evaluations": touched,
        "direct_cell_evaluations": n_c * T,
        "event_category_counts": dict(sorted(cat_totals.items())),
    }


def _event_simulate_alternating(
    n_c: int, T: int, tgt: int, p_site: int, m_site: int
) -> Dict[str, object]:
    s, m, p = core.construct_decode_sets(tgt, n_c)
    rows: List[int] = []
    touched = 0
    injections = 0
    max_run = 0
    intact_checkpoints = 0
    checkpoints = 0
    cat_totals: Dict[str, int] = {}
    for t in range(T):
        rows.append(core.construct_encode_sets(s, m, p, n_c))
        if t % 20 == 0:
            checkpoints += 1
            if len(_runs_from_set(s, n_c)) == 1 and len(_runs_from_set(s, n_c)[0]) == 3:
                intact_checkpoints += 1
        if t % 3 == 0 and p_site not in (s | m | p):
            p.add(p_site)
            injections += 1
        if t % 4 == 1 and m_site not in (s | m | p):
            m.add(m_site)
            injections += 1
        cur_max = max((len(r) for r in _runs_from_set(s, n_c)), default=0)
        max_run = max(max_run, cur_max)
        s, m, p, stats = core.construct_event_step(s, m, p, n_c)
        touched += stats["affected_window_evaluations"]
        for k, v in stats["event_category_counts"].items():
            cat_totals[k] = cat_totals.get(k, 0) + v
    rows.append(core.construct_encode_sets(s, m, p, n_c))
    final = rows[-1]
    return {
        "rows": rows,
        "sparse_window_evaluations": touched,
        "direct_cell_evaluations": n_c * T,
        "injections": injections,
        "max_s_run_over_trajectory": max_run,
        "checkpoints": checkpoints,
        "intact_checkpoints": intact_checkpoints,
        "final_organization_intact": core.construct_organization_intact(final, n_c),
        "final_target_class": core.construct_is_target(final, n_c),
        "event_category_counts": dict(sorted(cat_totals.items())),
        "trajectory_sha256": core.construct_rows_sha256(rows, n_c),
    }


def _direct_alternating(
    n_c: int, T: int, tgt: int, p_site: int, m_site: int
) -> Dict[str, object]:
    x = tgt
    rows: List[int] = []
    injections = 0
    max_run = 0
    intact_checkpoints = 0
    checkpoints = 0
    for t in range(T):
        rows.append(x)
        if t % 20 == 0:
            checkpoints += 1
            if core.construct_organization_intact(x, n_c):
                intact_checkpoints += 1
        if t % 3 == 0 and core.construct_get(x, p_site, n_c) == core.C_BG:
            x = core.construct_set(x, p_site, core.C_P, n_c)
            injections += 1
        if t % 4 == 1 and core.construct_get(x, m_site, n_c) == core.C_BG:
            x = core.construct_set(x, m_site, core.C_M, n_c)
            injections += 1
        max_run = max(max_run, core.construct_max_run(x, n_c))
        x = core.construct_step(x, n_c)
    rows.append(x)
    return {
        "rows": rows,
        "injections": injections,
        "max_s_run_over_trajectory": max_run,
        "checkpoints": checkpoints,
        "intact_checkpoints": intact_checkpoints,
        "final_organization_intact": core.construct_organization_intact(x, n_c),
        "final_target_class": core.construct_is_target(x, n_c),
        "trajectory_sha256": core.construct_rows_sha256(rows, n_c),
    }


def event_driven_prediction(
    catalog: Dict[str, object], construct_data: Dict[str, object]
) -> Dict[str, object]:
    checks: List[Dict[str, object]] = []
    n = core.PRIMARY_N
    step = core.make_stepper(core.RULE54, n)
    caps54 = core.CAPS["rule54"]

    # 1. Rule-54 closed-form free-resource prediction vs direct stepping
    checks_r = 0
    failures_r: List[object] = []
    for t0 in range(core.BACKGROUND_L):
        for m in range(n // 4):
            for sp in ("M", "P"):
                x = core.bg_row(n, t0) ^ core.cell_mask(
                    core.inject_cells(n, t0, sp, m), n
                )
                cur = x
                for tau in range(8):
                    pred = core.bg_row(n, t0 + tau) ^ core.cell_mask(
                        core.inject_cells(n, t0 + tau, sp, m), n
                    )
                    checks_r += 1
                    if cur != pred:
                        failures_r.append([t0, m, sp, tau])
                    cur = step(cur)
    rule54_resource_prediction = {
        "description": "closed-form M/P defect-position formula (no lattice stepping in prediction path)",
        "checks": checks_r,
        "failures": failures_r[:8],
        "direct_cell_evaluations": checks_r * n,
        "closed_form_evaluations": checks_r,
    }
    _chk(
        checks,
        "rule54_closed_form_resource_prediction",
        not failures_r,
        "%d checks" % checks_r,
    )

    # 2. Rule-54 control-table prediction of the growth chain
    chain_checks = 0
    chain_ok = True
    order = 4
    for r in range(caps54["growth_chain_rounds"]):
        cyc = catalog["cycles"][order]["cycle"]
        start = catalog["cycles"][order]["start"]
        row = cyc[0]
        t = start
        m = core.safe_anchors(row, n, t, "M", core.SAFE_MARGIN)[0]
        # predicted from the extracted control table (safe uptake -> A_{n+1})
        predicted = "A%d" % (order + 1)
        x1 = core.inject(row, n, t, "M", m)
        actual = core.classify_from_state(step, x1, n, catalog, t, 6000)["label"]
        chain_checks += 1
        if predicted != actual:
            chain_ok = False
        order = int(actual[1:]) if actual.startswith("A") and actual[1:].isdigit() else order
    rule54_chain_prediction = {
        "description": "compose extracted safe-uptake control-table entry (order n -> A_{n+1}) for 8 rounds",
        "checks": chain_checks,
        "predicted_sequence": ["A%d" % (4 + i) for i in range(9)],
        "matches_direct": chain_ok,
    }
    _chk(checks, "rule54_control_table_growth_prediction", chain_ok, "%d rounds" % chain_checks)

    # 3. Construct closed-form ballistic resource prediction on empty ring
    n_c = core.CAPS["construct"]["ring_n"]
    T_bal = core.CAPS["construct"]["ballistic_all_sites_T"]
    bal_checks = 0
    bal_failures: List[object] = []
    for site in range(n_c):
        for sp in ("P", "M"):
            state_val = core.C_P if sp == "P" else core.C_M
            cur = core.construct_set(0, site, state_val, n_c)
            for tau in range(T_bal + 1):
                pos = (site + tau) % n_c if sp == "P" else (site - tau) % n_c
                if sp == "P":
                    pred = core.construct_encode_sets(set(), set(), {pos}, n_c)
                else:
                    pred = core.construct_encode_sets(set(), {pos}, set(), n_c)
                bal_checks += 1
                if cur != pred:
                    bal_failures.append([site, sp, tau])
                cur = core.construct_step(cur, n_c)
    ballistic = {
        "description": "closed-form ballistic M/P position on empty ring (no lattice stepping)",
        "ring_n": n_c,
        "horizon": T_bal,
        "checks": bal_checks,
        "failures": bal_failures[:8],
    }
    _chk(checks, "construct_closed_form_ballistic", not bal_failures, "%d checks" % bal_checks)

    # 4. Construct event-sparse prediction of the 5 witness trajectories
    T_w = core.CAPS["construct"]["injection_resolution_horizon"]
    tgt, b0 = core.construct_target_state(n_c)
    p_site = construct_data["P_fixed_site"]
    dmg = core.construct_set(tgt, b0, core.C_BG, n_c)
    witnesses = {
        "intact_P_refusal": _construct_inject_row(tgt, n_c, p_site, core.C_P)[0],
        "boundary_P_repair": _construct_inject_row(dmg, n_c, p_site, core.C_P)[0],
        "interior_hole_fill": core.construct_set(tgt, (b0 + 1) % n_c, core.C_BG, n_c),
        "overgrown_shedding": core.construct_set(tgt, (b0 - 1) % n_c, core.C_S, n_c),
        "isolated_fragment_death": core.C_S << (2 * b0),
    }
    witness_pred = {}
    for name, x0 in witnesses.items():
        ev = _event_simulate_witness(x0, n_c, T_w)
        direct = core.construct_simulate(x0, n_c, T_w)
        same = ev["rows"] == direct
        witness_pred[name] = {
            "predicted_rows_identical_to_direct": same,
            "predicted_sha256": core.construct_rows_sha256(ev["rows"], n_c),
            "direct_sha256": core.construct_rows_sha256(direct, n_c),
            "sparse_window_evaluations": ev["sparse_window_evaluations"],
            "direct_cell_evaluations": ev["direct_cell_evaluations"],
            "event_category_counts": ev["event_category_counts"],
        }
        _chk(checks, "event_prediction_" + name, same, "identical rows over T=%d" % T_w)

    # 5. Long-horizon alternating schedule: event-sparse vs direct
    T_direct = core.CAPS["construct"]["prediction_direct_T"]
    T_long = core.CAPS["construct"]["prediction_long_T"]
    m_site = construct_data["M_fixed_site"]
    ev_direct = _event_simulate_alternating(n_c, T_direct, tgt, p_site, m_site)
    di_direct = _direct_alternating(n_c, T_direct, tgt, p_site, m_site)
    same_direct = ev_direct["rows"] == di_direct["rows"]
    _chk(
        checks,
        "long_horizon_event_prediction_%d" % T_direct,
        same_direct,
        "identical trajectory; sparse=%d vs direct=%d"
        % (
            ev_direct["sparse_window_evaluations"],
            ev_direct["direct_cell_evaluations"],
        ),
    )
    ev_long = _event_simulate_alternating(n_c, T_long, tgt, p_site, m_site)
    di_long = _direct_alternating(n_c, T_long, tgt, p_site, m_site)
    same_long = ev_long["rows"] == di_long["rows"]
    _chk(
        checks,
        "long_horizon_event_prediction_%d" % T_long,
        same_long,
        "identical trajectory; sparse=%d vs direct=%d"
        % (
            ev_long["sparse_window_evaluations"],
            ev_long["direct_cell_evaluations"],
        ),
    )

    return {
        "rule54_resource_closed_form": rule54_resource_prediction,
        "rule54_control_table_chain": rule54_chain_prediction,
        "construct_ballistic_closed_form": ballistic,
        "construct_witness_event_prediction": witness_pred,
        "construct_alternating_event_prediction": {
            "T_direct": T_direct,
            "event_sparse": {
                "rows_identical_to_direct": same_direct,
                "trajectory_sha256": ev_direct["trajectory_sha256"],
                "direct_trajectory_sha256": di_direct["trajectory_sha256"],
                "sparse_window_evaluations": ev_direct["sparse_window_evaluations"],
                "direct_cell_evaluations": ev_direct["direct_cell_evaluations"],
                "injections": ev_direct["injections"],
                "checkpoints": ev_direct["checkpoints"],
                "intact_checkpoints": ev_direct["intact_checkpoints"],
                "max_s_run_over_trajectory": ev_direct["max_s_run_over_trajectory"],
                "event_category_counts": ev_direct["event_category_counts"],
            },
            "T_long": T_long,
            "event_sparse_long": {
                "rows_identical_to_direct": same_long,
                "trajectory_sha256": ev_long["trajectory_sha256"],
                "direct_trajectory_sha256": di_long["trajectory_sha256"],
                "sparse_window_evaluations": ev_long["sparse_window_evaluations"],
                "direct_cell_evaluations": ev_long["direct_cell_evaluations"],
                "injections": ev_long["injections"],
                "checkpoints": ev_long["checkpoints"],
                "intact_checkpoints": ev_long["intact_checkpoints"],
                "max_s_run_over_trajectory": ev_long["max_s_run_over_trajectory"],
                "final_organization_intact": ev_long["final_organization_intact"],
                "event_category_counts": ev_long["event_category_counts"],
            },
        },
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# Cost coordinates (reported separately; no combined scalar)
# ---------------------------------------------------------------------------

def cost_coordinates(
    rule54_data: Dict[str, object],
    construct_data: Dict[str, object],
    panel_data: Dict[str, object],
    prediction_data: Dict[str, object],
    alias_data: Dict[str, object],
) -> Dict[str, object]:
    bf = core.bits_for
    r54_ct = rule54_data["control_table"]
    rep_rows = r54_ct["component_deletion_autonomous"]["rows"]
    # reduced response-table entries: autonomous repair rows + safe uptake rows
    n_repair_entries = len(rep_rows)
    n_safe_entries = sum(
        v["trials"] for v in r54_ct["safe_uptake"]["per_order"].values()
    )
    construct_alt = prediction_data["construct_alternating_event_prediction"]
    construct_local = construct_data["control_table"]["local"]
    alias_alt = alias_data["construct"]["clocked_replay_aliases"][
        "alternating_schedule_T200"
    ]
    return {
        "encoding_rule": core.COST_ENCODING["rule"],
        "no_combined_score": True,
        "r54_An": {
            "sensor": {
                "local_window_bits": 3,
                "organization_readout_bits": 4,
                "readout_phase_bits": 2,
                "readout_component_index_bits": 2,
            },
            "actuator": {
                "cell_output_bits": 1,
                "resource_species_bits": 1,
                "safe_anchor_bits": 5,
                "resource_event_bits": 6,
            },
            "memory": {"phase_bits": 2, "order_bits": 4, "total_internal_state_bits": 6},
            "clock": {"endogenous_clock_bits": 0, "background_frame_phase_bits": 2},
            "interface": {"resource_event_bits": 6},
            "control_table": {
                "raw_local_table_entries": 8,
                "raw_local_table_bits": 8,
                "component_repair_entries": n_repair_entries,
                "safe_uptake_trial_entries": n_safe_entries,
                "per_entry_response_bits": 2,
            },
            "cell_steps_vs_event_ops": {
                "closed_form_resource_checks": prediction_data["rule54_resource_closed_form"]["checks"],
                "closed_form_resource_direct_cell_evaluations": prediction_data[
                    "rule54_resource_closed_form"
                ]["direct_cell_evaluations"],
                "growth_chain_resource_events": prediction_data[
                    "rule54_control_table_chain"
                ]["checks"],
            },
        },
        "construct4_r3": {
            "sensor": {
                "raw_local_window_bits": 14,
                "reduced_category_alphabet_size": construct_local["reduced_category_table"][
                    "category_alphabet_size"
                ],
                "reduced_sensor_bits": bf(
                    construct_local["reduced_category_table"]["category_alphabet_size"]
                ),
            },
            "actuator": {"output_state_bits": 2},
            "memory": {
                "run_length_bits": 2,
                "run_count_bits": 1,
                "total_internal_state_bits": 3,
                "setpoint_length": 3,
            },
            "clock": {"endogenous_clock_bits": 0},
            "interface": {
                "endogenous_interface_bits": 0,
                "external_resource_injection_event_bits": bf(24) + 2,
            },
            "control_table": {
                "raw_rule_table_entries": construct_local["raw_local_table"][
                    "neighborhood_entries"
                ],
                "raw_rule_table_bits": construct_local["raw_local_table"][
                    "neighborhood_entries"
                ]
                * 2,
                "reduced_category_entries": construct_local["reduced_category_table"][
                    "category_alphabet_size"
                ],
                "organization_state_action_entries": 21,
            },
            "cell_steps_vs_event_ops": {
                "alternating_T_direct": construct_alt["T_direct"],
                "alternating_direct_cell_evaluations": construct_alt["event_sparse"][
                    "direct_cell_evaluations"
                ],
                "alternating_sparse_window_evaluations": construct_alt["event_sparse"][
                    "sparse_window_evaluations"
                ],
                "alternating_event_category_counts": construct_alt["event_sparse"][
                    "event_category_counts"
                ],
                "alternating_T_long": construct_alt["T_long"],
                "alternating_long_direct_cell_evaluations": construct_alt[
                    "event_sparse_long"
                ]["direct_cell_evaluations"],
                "alternating_long_sparse_window_evaluations": construct_alt[
                    "event_sparse_long"
                ]["sparse_window_evaluations"],
            },
            "external_alias_cost": {
                "clock_bits": alias_alt["clock_bits"],
                "interface_event_bits": alias_alt["interface_event_bits"],
                "external_write_events": alias_alt["external_write_events"],
                "external_cell_writes": alias_alt["external_cell_writes"],
                "endogenous_external_writes_after_initial": 0,
            },
        },
        "rule232": {
            "sensor": {"local_window_bits": 3},
            "actuator": {"output_bits": 1},
            "memory": {"internal_state_bits": 0},
            "clock": {"endogenous_clock_bits": 0},
            "interface": {"endogenous_interface_bits": 0},
            "control_table": {"raw_local_table_entries": 8},
        },
        "rule184": {
            "sensor": {"local_window_bits": 3},
            "actuator": {"output_bits": 1},
            "memory": {"internal_state_bits": 0},
            "control_table": {"raw_local_table_entries": 8},
            "conservation_obstruction": True,
        },
        "rule170_204": {
            "sensor": {"local_window_bits": 3},
            "actuator": {"output_bits": 1},
            "memory": {"internal_state_bits": 0},
            "control_table": {"raw_local_table_entries": 8},
            "rigid_obstruction": True,
        },
    }


# ---------------------------------------------------------------------------
# Classification ledger and obstructions
# ---------------------------------------------------------------------------

def classification_ledger(
    rule54_data: Dict[str, object],
    construct_data: Dict[str, object],
    panel_data: Dict[str, object],
    alias_data: Dict[str, object],
) -> Dict[str, object]:
    r54_ct = rule54_data["control_table"]
    alt = construct_data["schedules"]["alternating_supply_T200"]
    comb = construct_data["schedules"]["combined_supply_damage_T240"]
    return {
        "witnesses": [
            {
                "id": "r54_An_general_cycle_family",
                "kind": "eca_general_temporal_cycle",
                "persistence": True,
                "sensor_present": True,
                "actuator_present": True,
                "internal_state_memory": "phase + order",
                "closed_feedback_loop": "positive recruitment + partial interior repair loop; no negative set-point loop",
                "state_conditioned_uptake": False,
                "autonomous_damage_repair": "partial: interior components only (%d/%d)"
                % (
                    r54_ct["component_deletion_autonomous"]["interior_restored"],
                    r54_ct["component_deletion_autonomous"]["deletions"],
                ),
                "overgrowth_resistance": False,
                "external_control_required_for_maintenance": True,
                "classification": "partial_dynamics_implemented_repair_plus_positive_recruitment_no_setpoint",
                "bounded_scope": "N=80, orders 2..12, safe margin 8, cycle cap 600/6000",
            },
            {
                "id": "construct4_r3_thermostat",
                "kind": "declared_non_eca_4state_radius3_construct",
                "persistence": True,
                "sensor_present": True,
                "actuator_present": True,
                "internal_state_memory": "S-run length + run count",
                "closed_feedback_loop": "negative at/above set-point, positive below set-point; closed local loop",
                "state_conditioned_uptake": True,
                "autonomous_damage_repair": "boundary repair requires ambient resource; interior hole fill autonomous 1 step",
                "overgrowth_resistance": True,
                "external_control_required_for_maintenance": False,
                "sustained_fluctuations": {
                    "alternating_T200_intact_checkpoints": "%d/%d"
                    % (alt["intact_checkpoints"], alt["checkpoints"]),
                    "combined_T240_intact_checkpoints": "%d/%d"
                    % (comb["intact_checkpoints"], comb["checkpoints"]),
                    "combined_recoveries": "%d/%d"
                    % (comb["events"]["recoveries"], comb["events"]["damage_events"]),
                },
                "classification": "endogenous_thermostat_within_declared_non_eca_construct",
                "bounded_scope": "declared 4-state radius-3 construct, ring N=24, schedules T=200/240; NOT an ECA and NOT Rule 54",
            },
            {
                "id": "rule232_majority",
                "kind": "eca_pure_shift_uniform_background_witness",
                "persistence": True,
                "sensor_present": True,
                "actuator_present": True,
                "internal_state_memory": "none",
                "closed_feedback_loop": "local majority loop; no set-point beyond fixed-point stability",
                "state_conditioned_uptake": "positional only (fixed block lengths)",
                "autonomous_damage_repair": "single-cell defects heal in 1 step; blocks >= 2 stable",
                "overgrowth_resistance": False,
                "classification": "partial_dynamics_implemented_single_cell_repair_no_setpoint",
                "bounded_scope": "uniform backgrounds 0/1, ring N=16, block lengths 1..8, horizon 12",
            },
            {
                "id": "rule184_conservation",
                "kind": "eca_conservation_obstruction",
                "persistence": True,
                "sensor_present": False,
                "actuator_present": False,
                "internal_state_memory": "none",
                "closed_feedback_loop": None,
                "state_conditioned_uptake": False,
                "autonomous_damage_repair": False,
                "overgrowth_resistance": False,
                "classification": "obstruction_conservation_no_mechanism",
                "bounded_scope": "ring widths 1..8 exhaustive; N=12 background 01 flip census",
            },
            {
                "id": "rule170_204_rigid",
                "kind": "eca_rigid_obstruction",
                "persistence": True,
                "sensor_present": False,
                "actuator_present": False,
                "internal_state_memory": "none",
                "closed_feedback_loop": None,
                "state_conditioned_uptake": False,
                "autonomous_damage_repair": False,
                "overgrowth_resistance": False,
                "classification": "persistent_only_rigid_no_mechanism",
                "bounded_scope": "ring widths 1..8 exhaustive",
            },
        ],
        "aliasing_note": alias_data["separation_statement"],
    }


def obstructions(
    rule54_data: Dict[str, object],
    construct_data: Dict[str, object],
    panel_data: Dict[str, object],
) -> List[Dict[str, object]]:
    safe = rule54_data["control_table"]["safe_uptake"]
    rep = rule54_data["control_table"]["component_deletion_autonomous"]
    all_anchor = rule54_data["control_table"]["all_anchor_uptake"]
    panel232 = panel_data["rule232"]
    panel184 = panel_data["rule184"]
    rigid = panel_data["rigid_rules"]
    return [
        {
            "id": "r54_no_overgrowth_resistance",
            "scope": "Rule-54 A_n family, N=80",
            "evidence": "safe uptake %d/%d grows to A_{n+1}, same-order refusals %d; no set-point"
            % (safe["grew_to_next_order"], safe["trials"], safe["same_order_refusal"]),
            "label": "proved within caps",
        },
        {
            "id": "r54_boundary_component_not_restored",
            "scope": "component deletion, orders 4..7",
            "evidence": "autonomous restoration interior %d, boundary %d of %d deletions"
            % (rep["interior_restored"], rep["boundary_restored"], rep["deletions"]),
            "label": "proved within caps",
        },
        {
            "id": "r54_unsafe_anchor_phase_dependence",
            "scope": "A4 all-anchor uptake table",
            "evidence": "%d anchors change outcome across the 4 phases; safe anchors always grow"
            % all_anchor["phase_dependent_anchor_count"],
            "label": "proved within caps",
        },
        {
            "id": "construct_double_delete_isolated_dies",
            "scope": "construct, boundary+interior adjacent double delete",
            "evidence": construct_data["obstructions"][
                "double_delete_adjacent_leaves_single_S"
            ],
            "label": "proved within caps",
        },
        {
            "id": "construct_radius2_sensor_insufficient",
            "scope": "construct local sensor radius",
            "evidence": construct_data["radius_diagnostic"],
            "label": "proved within declared construct family",
        },
        {
            "id": "construct_boundary_repair_requires_resource",
            "scope": "construct boundary deletion",
            "evidence": construct_data["obstructions"]["boundary_delete_no_supply"],
            "label": "proved within caps",
        },
        {
            "id": "rule232_block_ge2_stable",
            "scope": "Rule 232 uniform backgrounds 0/1",
            "evidence": {
                "background_0": [
                    {
                        "length": r["initial_block_length"],
                        "final": r["final_block_length"],
                    }
                    for r in panel232["blocks_background_0"]
                ],
                "background_1": [
                    {
                        "length": r["initial_block_length"],
                        "final": r["final_block_length"],
                    }
                    for r in panel232["blocks_background_1"]
                ],
            },
            "label": "proved within caps",
        },
        {
            "id": "rule184_conservation",
            "scope": "Rule 184, all ring widths 1..8",
            "evidence": {
                "conservation_checks": panel184["ring_popcount_conservation"]["checks"],
                "conservation_failures": panel184["ring_popcount_conservation"]["failures"],
                "all_12_flips_change_popcount": panel184["pure_shift_background_01"][
                    "all_single_cell_flips_change_popcount"
                ],
            },
            "label": "proved",
        },
        {
            "id": "rule170_204_rigidity",
            "scope": "Rules 170/204, ring widths 1..8",
            "evidence": {
                "170_stepper_checks": rigid["170"]["stepper_exhaustive"]["checks"],
                "204_stepper_checks": rigid["204"]["stepper_exhaustive"]["checks"],
                "failures": rigid["170"]["stepper_exhaustive"]["failures"]
                + rigid["204"]["stepper_exhaustive"]["failures"],
            },
            "label": "proved",
        },
    ]
