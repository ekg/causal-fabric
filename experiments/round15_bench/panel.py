"""Panel-wide generic homeostatic-pipeline benchmark over the ECA panel.

Panel: required rules 110, 54, 184, 30, 45, 22, 90, 0, 255 plus controls
8, 170, 204.  Pure-shift backgrounds are selected by a declared exact policy;
committed Round-14 selections are parsed as read-only provenance with SHA-256.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from . import eca, model

ROOT = Path(__file__).resolve().parents[2]
R14_BENCH_RESULTS = ROOT / "experiments/round14_bench/data/results.json"

HORIZON = 60
CYCLE_CAP = 400
MAX_COMPONENT_CAP = 4
SPREADING_DEFECT_FRACTION = "max_defect_count > n // 2 or max_component_count > 4"
ALT_BACKGROUNDS: Dict[int, Tuple[str, int, int]] = {
    54: ("0011", 4, 2),
    110: ("0111", 4, 2),
}


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def panel_settings() -> List[Dict[str, object]]:
    out = []
    for rule in eca.ALL_RULES:
        pmax = 14 if rule == 110 else 8
        sel = eca.select_pure_shift_background(rule, pmax)
        n = eca.panel_ring_width(int(sel["p"]), 48)
        out.append({"rule": rule, "pmax": pmax, "selected": sel, "ring_n": n})
    return out


def background_selection_provenance() -> Dict[str, object]:
    settings = panel_settings()
    provenance: Dict[str, object] = {
        "policy": "max p, then max temporal_period L, then lexicographically smallest word; p<=14 for Rule 110, p<=8 otherwise",
        "selected": {},
        "external_comparison": {
            "file": "experiments/round14_bench/data/results.json",
            "comparisons": [],
            "failures": [],
        },
    }
    committed = None
    if R14_BENCH_RESULTS.exists():
        raw = R14_BENCH_RESULTS.read_bytes()
        committed = json.loads(raw.decode("utf-8"))
        provenance["external_comparison"]["sha256"] = hashlib.sha256(raw).hexdigest()
        provenance["external_comparison"]["bytes"] = len(raw)
    else:
        provenance["external_comparison"]["failures"].append("missing_round14_bench_results")
    for item in settings:
        rule = int(item["rule"])
        sel = item["selected"]
        provenance["selected"][str(rule)] = {
            "pmax": item["pmax"],
            "ring_n": item["ring_n"],
            "selected": sel,
        }
        if committed is not None:
            prev = committed.get("background_selection", {}).get(str(rule), {}).get(
                "selected", {}
            )
            for field in ("word", "p", "s", "temporal_period"):
                ours = sel.get(field)
                theirs = prev.get(field)
                ok = ours == theirs
                provenance["external_comparison"]["comparisons"].append(
                    {
                        "rule": rule,
                        "field": field,
                        "ours": ours,
                        "committed": theirs,
                        "match": ok,
                    }
                )
                if not ok:
                    provenance["external_comparison"]["failures"].append(
                        "%d:%s" % (rule, field)
                    )
    provenance["external_comparison"]["comparison_count"] = len(
        provenance["external_comparison"]["comparisons"]
    )
    provenance["external_comparison"]["failure_count"] = len(
        provenance["external_comparison"]["failures"]
    )
    return provenance


def _run_generic_trajectory(rule: int, sel: Dict[str, object], n: int) -> Dict[str, object]:
    step = eca.make_stepper(rule, n)
    bg0 = eca.periodic_row(sel, n, 0)
    seed = bg0 ^ 0b11
    # simulate HORIZON steps for exact trajectory statistics
    row = seed
    trajectory_rows = [row]
    row_steps = 0
    for _ in range(HORIZON):
        row = step(row)
        row_steps += 1
        trajectory_rows.append(row)
    defect_counts = []
    component_counts = []
    max_gaps = []
    for t, x in enumerate(trajectory_rows):
        st = eca.defect_stats_against(x, n, eca.periodic_row(sel, n, t))
        defect_counts.append(st["defect_count"])
        component_counts.append(st["component_count"])
        max_gaps.append(st["max_gap"])
    # cycle detection (counted)
    count = [0]

    def counted(x: int) -> int:
        count[0] += 1
        return step(x)

    cycle, cycle_start, period = eca.cycle_of(counted, seed, CYCLE_CAP)
    row_steps += count[0]
    if cycle is None:
        cycle_info = {
            "cycle_found": False,
            "period": None,
            "cycle_key_sha256": None,
            "max_defect_count": max(defect_counts),
            "max_component_count": max(component_counts),
        }
        kind = "unresolved_cap"
        target_key = None
        target_cycle = None
    else:
        key = eca.cycle_key(cycle, n)
        cycle_def = []
        cycle_comp = []
        for idx, x in enumerate(cycle):
            st = eca.defect_stats_against(
                x, n, eca.periodic_row(sel, n, cycle_start + idx)
            )
            cycle_def.append(st["defect_count"])
            cycle_comp.append(st["component_count"])
        cycle_info = {
            "cycle_found": True,
            "period": period,
            "start": cycle_start,
            "cycle_key_sha256": eca.cycle_key_sha256(key, n),
            "cycle_rows_sha256": eca.rows_sha256(cycle, n),
            "max_defect_count": max(cycle_def),
            "max_component_count": max(cycle_comp),
            "min_defect_count": min(cycle_def),
            "min_component_count": min(cycle_comp),
        }
        target_key = key
        target_cycle = cycle
        if all(d == 0 for d in defect_counts[-1:]) and max(defect_counts) <= 2:
            kind = "vacuous_collapse"
        elif (
            max(cycle_def) > n // 2 or max(cycle_comp) > MAX_COMPONENT_CAP
        ):
            kind = "spreading"
        else:
            kind = "localized_cycle"
    return {
        "rule": rule,
        "ring_n": n,
        "background": sel,
        "seed_word": eca.int_to_word(seed, n),
        "seed_sha256": eca.row_sha256(seed, n),
        "trajectory_horizon": HORIZON,
        "trajectory_sha256": eca.rows_sha256(trajectory_rows, n),
        "row_steps_simulated": row_steps,
        "cell_steps": row_steps * n,
        "max_defect_count_trajectory": max(defect_counts),
        "max_component_count_trajectory": max(component_counts),
        "cycle": cycle_info,
        "kind": kind,
        "target_key": target_key,
        "target_cycle": target_cycle,
    }


def _localized_experiments(
    base: Dict[str, object], sel: Dict[str, object]
) -> Dict[str, object]:
    rule = int(base["rule"])
    n = int(base["ring_n"])
    step = eca.make_stepper(rule, n)
    target_key = base["target_key"]
    target_cycle = base["target_cycle"]
    assert target_key is not None and target_cycle is not None
    ref = target_cycle[0]
    t_ref = int(base["cycle"]["start"])
    row_steps = 0

    def classify(x0: int):
        nonlocal row_steps
        count = [0]

        def counted(x: int) -> int:
            count[0] += 1
            return step(x)

        cyc, st, per = eca.cycle_of(counted, x0, CYCLE_CAP)
        row_steps += count[0]
        if cyc is None:
            return "CAP", None, None
        return ("target" if eca.cycle_key(cyc, n) == target_key else "other"), cyc, st

    # persistence checks (cycle period rows)
    persistence_checks = 0
    persistence_failures = 0
    for idx in range(len(target_cycle)):
        persistence_checks += 1
        if step(target_cycle[idx]) != target_cycle[(idx + 1) % len(target_cycle)]:
            persistence_failures += 1

    stats = eca.defect_stats_against(
        ref, n, eca.periodic_row(sel, n, t_ref)
    )
    defect_cells = list(stats["defect_cells"])
    sites = sorted(set(defect_cells[:4] + [0, n // 2]))
    damage_outcomes: Dict[str, int] = {}
    damage_details = []
    for cell in sites:
        lab, _, _ = classify(ref ^ (1 << cell))
        damage_outcomes[lab] = damage_outcomes.get(lab, 0) + 1
        damage_details.append(
            {"cell": cell, "is_defect_cell": cell in defect_cells, "outcome": lab}
        )

    resource_positions = sorted(set([n // 4, n // 2, (3 * n) // 4]))
    resource_outcomes: Dict[str, int] = {}
    resource_details = []
    for pos in resource_positions:
        y = ref ^ (1 << pos) ^ (1 << ((pos + 1) % n))
        lab, _, _ = classify(y)
        resource_outcomes[lab] = resource_outcomes.get(lab, 0) + 1
        resource_details.append({"position": pos, "outcome": lab})

    over_positions = [n // 4, (3 * n) // 8, (5 * n) // 8]
    overgrowth_rows = []
    for k in range(1, 4):
        y = ref
        for pos in over_positions[:k]:
            y = y ^ (1 << pos) ^ (1 << ((pos + 1) % n))
        lab, _, _ = classify(y)
        overgrowth_rows.append({"k": k, "outcome": lab})

    fluct_rounds = []
    y = ref
    for r in range(3):
        site = sites[r % len(sites)] if sites else 0
        y = y ^ (1 << site)
        lab, cyc, _ = classify(y)
        ok = lab == "target"
        fluct_rounds.append({"round": r, "site": site, "target_after_flip": ok})
        if cyc is not None:
            y = cyc[0]

    # internal-state-conditioned resource response: fixed placement, state=cycle phase
    cond_rows = []
    cond_outcomes = []
    for idx, x in enumerate(target_cycle[:8]):
        pos = n // 2
        y = x ^ (1 << pos) ^ (1 << ((pos + 1) % n))
        lab, _, _ = classify(y)
        cond_outcomes.append(lab)
        cond_rows.append({"cycle_index": idx, "outcome": lab})
    conditioned = len(set(cond_outcomes)) > 1

    # readout sufficiency on states=cycle rows, outcome = resource outcome target
    states = ["phase_%d" % i for i in range(len(cond_rows))]
    outcomes = [r["outcome"] == "target" for r in cond_rows]
    readouts = {
        "defect_count": [
            eca.defect_stats_against(
                target_cycle[i],
                n,
                eca.periodic_row(sel, n, int(base["cycle"]["start"]) + i),
            )["defect_count"]
            for i in range(len(cond_rows))
        ],
        "full_row": [eca.row_sha256(target_cycle[i], n) for i in range(len(cond_rows))],
    }
    suff = model.readout_sufficiency(states, outcomes, readouts)

    # conservation check if popcount is invariant across cycle
    cycle_popcounts = {eca.popcount(x) for x in target_cycle}
    popcount_conserved_on_cycle = len(cycle_popcounts) == 1

    coordinates = {
        "unresolved_cap": False,
        "target_is_background": False,
        "persistence": persistence_failures == 0,
        "dynamics_implemented_response": True,
        "rule_consistent": True,
        "external_script_override": False,
        "internal_state_conditioned_uptake": conditioned,
        "restoration": damage_outcomes.get("target", 0) > 0,
        "overgrowth_resistance": all(r["outcome"] == "target" for r in overgrowth_rows),
        "fluctuation_persistence": all(r["target_after_flip"] for r in fluct_rounds),
        "minimal_condition_satisfied": bool(
            conditioned and any(v["sufficient"] for v in suff.values())
        ),
    }
    return {
        "persistence": {
            "checks": persistence_checks,
            "failures": persistence_failures,
        },
        "defect_sites": sites,
        "damage": {"outcomes": damage_outcomes, "details": damage_details},
        "resource": {"outcomes": resource_outcomes, "details": resource_details},
        "overgrowth": overgrowth_rows,
        "fluctuation": fluct_rounds,
        "resource_conditioning": {
            "rows": cond_rows,
            "outcomes": cond_outcomes,
            "conditioned": conditioned,
            "readout_sufficiency": suff,
        },
        "cycle_popcounts": sorted(cycle_popcounts),
        "popcount_conserved_on_cycle": popcount_conserved_on_cycle,
        "coordinates": coordinates,
        "classification": model.classify_coordinates(coordinates),
        "row_steps_simulated": row_steps,
        "cell_steps": row_steps * n,
    }


def pipeline() -> Dict[str, object]:
    settings = panel_settings()
    per_rule: Dict[str, object] = {}
    total_cell_steps = 0
    total_trials = 0
    for item in settings:
        rule = int(item["rule"])
        sel = item["selected"]
        n = int(item["ring_n"])
        base = _run_generic_trajectory(rule, sel, n)
        row_steps = int(base["row_steps_simulated"])
        trials = 1
        local = None
        if base["kind"] == "localized_cycle":
            local = _localized_experiments(base, sel)
            row_steps += int(local["row_steps_simulated"])
            trials += len(local["damage"]["details"]) + len(
                local["resource"]["details"]
            ) + len(local["overgrowth"]) + len(local["fluctuation"])
        # remove non-serializable target key/cycle from record
        rec = {
            "rule": rule,
            "ring_n": n,
            "background": sel,
            "seed_word": base["seed_word"],
            "seed_sha256": base["seed_sha256"],
            "trajectory_sha256": base["trajectory_sha256"],
            "kind": base["kind"],
            "cycle": base["cycle"],
            "max_defect_count_trajectory": base["max_defect_count_trajectory"],
            "max_component_count_trajectory": base[
                "max_component_count_trajectory"
            ],
            "localized": local,
            "row_steps_simulated": row_steps,
            "cell_steps": row_steps * n,
            "configurations_checked": trials,
        }
        if base["kind"] == "vacuous_collapse":
            rec["classification"] = "vacuous_background_target"
        elif base["kind"] == "unresolved_cap":
            rec["classification"] = "unresolved_cap"
        elif base["kind"] == "spreading":
            rec["classification"] = "spreading"
        else:
            rec["classification"] = local["classification"]
        rec["cost_vector"] = model.make_cost_vector(
            cell_steps=row_steps * n,
            trajectories_checked=trials,
            configurations_checked=trials,
            uptake_experiments=(
                len(local["resource"]["details"]) if local is not None else 0
            )
            + (len(local["resource_conditioning"]["rows"]) if local else 0),
            restoration_experiments=(
                len(local["damage"]["details"]) if local is not None else 0
            ),
            overgrowth_experiments=(
                len(local["overgrowth"]) if local is not None else 0
            ),
            fluctuation_experiments=(
                len(local["fluctuation"]) if local is not None else 0
            ),
            internal_state_labels=(
                len(local["resource_conditioning"]["rows"]) if local else 1
            ),
            readout_bits=model.bits_for(
                len(local["resource_conditioning"]["rows"]) if local else 1
            ),
            action_alphabet_size=3,
            actuator_bits=model.bits_for(3),
            memory_bits=model.bits_for(
                len(local["resource_conditioning"]["rows"]) if local else 1
            ),
            controller_table_entries=(
                len(local["resource_conditioning"]["rows"]) if local else 1
            ),
            interface_alphabet_size=1 + 2 * max(1, n // 4),
            interface_bits_per_step=model.bits_for(1 + 2 * max(1, n // 4)),
            environment_bits_per_step=0,
            interface_schedule_bits=model.bits_for(HORIZON + 1)
            + 2
            + model.bits_for(max(1, n // 4)),
            clock_bits=model.bits_for(int(sel["temporal_period"])),
            encoder_bits=8 + model.bits_for(n + 1) + 2 + model.bits_for(HORIZON + 1),
            row_bits=n,
        )
        per_rule[str(rule)] = rec
        total_cell_steps += row_steps * n
        total_trials += trials
    return {
        "per_rule": per_rule,
        "total_cell_steps": total_cell_steps,
        "total_trials": total_trials,
        "rules_total": len(settings),
    }


def conservation_obstruction() -> Dict[str, object]:
    """Exact popcount conservation checks for Rules 170, 184, 204 and Rule-184 use."""
    checks = 0
    failures: List[object] = []
    for rule in (170, 184, 204):
        for n in range(1, 9):
            step = eca.make_stepper(rule, n)
            for x in range(1 << n):
                checks += 1
                if eca.popcount(step(x)) != eca.popcount(x):
                    failures.append([rule, n, x])
    # Rule-184 localized cycle obstruction: any single-cell flip changes popcount,
    # while the target cycle has fixed popcount.
    n = 48
    sel = eca.select_pure_shift_background(184, 8)
    base = _run_generic_trajectory(184, sel, n)
    target_cycle = base["target_cycle"]
    target_pop = sorted({eca.popcount(x) for x in target_cycle})
    ref = target_cycle[0]
    flips = []
    for cell in range(n):
        y = ref ^ (1 << cell)
        flips.append(
            {
                "cell": cell,
                "popcount": eca.popcount(y),
                "equals_target_popcount": eca.popcount(y) in target_pop,
            }
        )
    return {
        "rules_checked": [170, 184, 204],
        "ring_widths": list(range(1, 9)),
        "checks": checks,
        "failures": failures,
        "rule184_cycle_popcounts": target_pop,
        "rule184_single_cell_flips": len(flips),
        "rule184_flips_preserving_popcount": sum(
            1 for f in flips if f["equals_target_popcount"]
        ),
        "note": "flipping one cell always changes popcount by +/-1; a cycle with fixed popcount cannot be regained from a popcount-changed flip",
    }


def cap_sensitivity() -> Dict[str, object]:
    """Background and cap changes that flip exact panel classifications."""
    settings = {int(it["rule"]): it for it in panel_settings()}
    alt_rows = []
    for rule, (word, p, s) in sorted(ALT_BACKGROUNDS.items()):
        primary = settings[rule]
        n_primary = int(primary["ring_n"])
        base_primary = _run_generic_trajectory(rule, primary["selected"], n_primary)
        sel_alt = eca.select_pure_shift_background(rule, 8)
        # Verify the declared alt word is a valid pure-shift background for rule.
        alt_candidates = {
            (str(c["word"]), int(c["p"]), int(c["s"])): c
            for c in eca.pure_shift_candidates(rule, 8)
        }
        key = (word, p, s)
        valid_alt = key in alt_candidates
        alt_sel = {
            "rule": rule,
            "word": word,
            "p": p,
            "s": s,
            "temporal_period": p // math.gcd(p, s),
            "background_id": "alt_r%d_p%d_%s_s%d" % (rule, p, word, s),
            "minimal_period": p,
        }
        n_alt = eca.panel_ring_width(p, 48)
        base_alt = _run_generic_trajectory(rule, alt_sel, n_alt)
        alt_rows.append(
            {
                "rule": rule,
                "primary_background": primary["selected"],
                "alt_background": alt_sel,
                "alt_background_valid_pure_shift": valid_alt,
                "primary_ring_n": n_primary,
                "alt_ring_n": n_alt,
                "primary_kind": base_primary["kind"],
                "alt_kind": base_alt["kind"],
                "classification_flips": base_primary["kind"] != base_alt["kind"],
            }
        )
    # max-component threshold sweep on selected panel cycles
    threshold_rows = []
    for rule in eca.ALL_RULES:
        it = settings[rule]
        base = _run_generic_trajectory(rule, it["selected"], int(it["ring_n"]))
        cyc = base["cycle"]
        max_comp = cyc.get("max_component_count")
        max_def = cyc.get("max_defect_count")
        labels = {}
        for thr in (4, 8, 12, 16):
            if not cyc.get("cycle_found"):
                labels[str(thr)] = base["kind"]
            elif base["kind"] == "vacuous_collapse":
                labels[str(thr)] = "vacuous_collapse"
            elif max_comp is not None and max_comp > thr:
                labels[str(thr)] = "exceeds_component_cap"
            else:
                labels[str(thr)] = "within_component_cap"
        threshold_rows.append(
            {
                "rule": rule,
                "max_component_count": max_comp,
                "labels_by_threshold": labels,
                "flips_between_4_and_12": labels["4"] != labels["12"],
            }
        )
    return {
        "alt_background_rows": alt_rows,
        "alt_background_flip_count": sum(
            1 for r in alt_rows if r["classification_flips"]
        ),
        "threshold_rows": threshold_rows,
        "threshold_flip_count": sum(
            1 for r in threshold_rows if r["flips_between_4_and_12"]
        ),
    }


def collect() -> Dict[str, object]:
    selection = background_selection_provenance()
    pipe = pipeline()
    cons = conservation_obstruction()
    caps = cap_sensitivity()
    return {
        "panel": {
            "required": list(eca.PANEL_RULES),
            "controls": list(eca.CONTROL_RULES),
            "all_rules": list(eca.ALL_RULES),
        },
        "background_selection": selection,
        "pipeline": pipe,
        "conservation_obstruction": cons,
        "cap_sensitivity": caps,
    }
