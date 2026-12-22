"""Deterministic Round 7B lane-2 benchmark driver.

Writes ``results.json`` and ``manifest.json`` in this directory.  Every sweep
is bounded and exact (integer / bitmask arithmetic, exhaustive small searches);
no asymptotic claim is made from these finite sizes.  Wall-clock timestamps are
never stored in results.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from .core import (
    ALPHABET,
    HIDDEN_END_RESTRICTION,
    ObservationRestriction,
    assign_wallclock_durations,
    ceil_log2,
    free_trajectories,
    ring_event_step,
    ring_trajectories,
    verify_ring_event_protocol,
)
from .observation import (
    evaluate_signatures,
    min_fixed_sensors,
    min_individual_observations,
    solve_min_queries_adaptive,
    timed_sensor_schedule_search,
    trajectory_signature,
)
from .control import (
    ControlEnvironment,
    LayeredPolicy,
    TransducerPolicy,
    clairvoyant_mask_evaluation,
    find_plan_noncausality_witness,
    min_actuator_mask_clairvoyant,
    min_actuator_mask_layered,
    min_actuator_mask_transducer_k1,
    observation_endpoints,
    observation_sensor_cells,
    policy_cost,
    replay_policy_event_record,
    synthesize_layered_policy,
    synthesize_transducer_policy,
    verify_layered_policy,
    verify_transducer_policy,
)
from .quotients import (
    explicit_clock_recovery,
    layered_quotient,
    time_invariant_quotient,
)

HELDOUT_RULES = (20, 38, 57, 58, 75, 77, 78, 87, 92, 102, 118, 147, 178, 184, 187, 235)
PARAMS = {
    "heldout_rules": list(HELDOUT_RULES),
    "sensor_free_w": 2,
    "sensor_free_h": 2,
    "sensor_heldout_w": 3,
    "sensor_heldout_h": 2,
    "sensor_ring_cells": 3,
    "query_witness_rule": 20,
    "query_witness_initial_states": [0, 1, 3, 4],
    "control_free_w": 2,
    "control_free_h": 2,
    "control_ring_cells": 3,
    "control_target": 0,
    "quotient_clock_witness_rule": 15,
    "quotient_clock_witness_w": 4,
    "quotient_clock_witness_h": 1,
    "seeds": "none (deterministic enumeration)",
}


def _cmp(a: Sequence[int], b: Sequence[int]) -> dict:
    out = {"lt": 0, "eq": 0, "gt": 0}
    for x, y in zip(a, b):
        if x is None or y is None:
            continue
        if x < y:
            out["lt"] += 1
        elif x == y:
            out["eq"] += 1
        else:
            out["gt"] += 1
    return out


def _dist(values: Sequence) -> dict:
    counts: Dict[str, int] = {}
    for v in values:
        key = str(v)
        counts[key] = counts.get(key, 0) + 1
    return {k: counts[k] for k in sorted(counts, key=lambda z: (z == "None", z))}


def _restriction_dict(rest: ObservationRestriction) -> dict:
    return {
        "visible_end": rest.visible_end,
        "end_map": list(rest.end_map),
        "allowed_channels": list(rest.allowed_channels) if rest.allowed_channels is not None else None,
        "read_quota_per_epoch": rest.read_quota_per_epoch,
    }


def _serialize_policy(policy, env: ControlEnvironment) -> dict:
    obs = policy.obs_map
    base = {
        "kind": "layered" if isinstance(policy, LayeredPolicy) else "time_invariant",
        "mask": policy.mask,
        "mask_cells": [
            [i for i in range(policy.w) if (policy.mask >> i) & 1]
        ][0],
        "observation": obs.name,
        "observation_alphabet_size": obs.alphabet_size,
        "observation_reads_per_epoch": obs.reads_per_epoch,
        "uses_end_events": obs.uses_end_events,
        "cost": policy_cost(policy, env),
    }
    if isinstance(policy, LayeredPolicy):
        base["actions_by_epoch"] = [list(row) for row in policy.actions]
    else:
        base["controller_states"] = policy.states
        base["actions_by_controller_state"] = [list(row) for row in policy.actions]
        base["next_state_by_controller_state"] = [list(row) for row in policy.next_state]
    return base


# ---------------------------------------------------------------------------
# Sensor channels, timed sensor schedules and observation restriction
# ---------------------------------------------------------------------------


def run_sensor_panel() -> Tuple[dict, dict]:
    from experiments.context4_use import core as c4

    w, h = 2, 2
    restrictions = {
        "hidden": HIDDEN_END_RESTRICTION,
        "end_left": ObservationRestriction(end_map=(0, 0, 1, 1)),
        "end_right": ObservationRestriction(end_map=(0, 1, 0, 1)),
        "visible": ObservationRestriction(),
    }
    rows_by_restriction: Dict[str, List[dict]] = {}
    agg_by_restriction: Dict[str, dict] = {}
    baseline_checks = 0
    baseline_mismatches = 0
    opt_signature_checks = 0
    opt_signature_mismatches = 0
    mask_evaluations = 0
    for name, rest in restrictions.items():
        rows = []
        for r in range(256):
            trajs = free_trajectories(r, w, h)
            fx = min_fixed_sensors(trajs, w, h, rest)
            tm = timed_sensor_schedule_search(trajs, w, h, rest)
            row = {
                "rule": r,
                "fixed_min": fx["min_sensor_count"],
                "fixed_optimal_masks": fx["optimal_masks"],
                "timed_max_ports": tm["min_max_ports"],
                "timed_schedule": tm["min_max_ports_schedule"],
                "timed_schedule_union": tm["min_max_ports_schedule_union"],
                "min_union_channels": tm["min_union_channels"],
                "trajectory_count": len(trajs),
            }
            mask_evaluations += fx["masks_evaluated"]
            if name == "hidden":
                base = c4.sensor_search(c4.free_trajectories(r, w, h), w, h)[
                    "exact_min_sensor_count"
                ]
                baseline_checks += 1
                if base != fx["min_sensor_count"]:
                    baseline_mismatches += 1
                row["context4_use_grouped_min"] = base
            labels = [tr.x0 for tr in trajs]
            for opt_mask in fx["optimal_masks"][:1]:
                sigs = [
                    trajectory_signature(tr, h, (opt_mask,) * (h + 1), rest)
                    for tr in trajs
                ]
                ev = evaluate_signatures(trajs, sigs, labels)
                opt_signature_checks += len(trajs) * (h + 1)
                if not ev["valid"] or ev["ambiguous_label_pairs"] != 0:
                    opt_signature_mismatches += 1
            if tm["min_max_ports_schedule"] is not None:
                sched = tuple(tm["min_max_ports_schedule"])
                sigs = [
                    trajectory_signature(tr, h, sched, rest) for tr in trajs
                ]
                ev = evaluate_signatures(trajs, sigs, labels)
                opt_signature_checks += len(trajs) * (h + 1)
                if not ev["valid"] or ev["ambiguous_label_pairs"] != 0:
                    opt_signature_mismatches += 1
            rows.append(row)
        rows_by_restriction[name] = rows
        fixed = [row["fixed_min"] for row in rows]
        timed = [row["timed_max_ports"] for row in rows]
        wins = [
            row["rule"]
            for row in rows
            if row["fixed_min"] is not None
            and row["timed_max_ports"] is not None
            and row["timed_max_ports"] < row["fixed_min"]
        ]
        agg_by_restriction[name] = {
            "fixed_min_distribution": _dist(fixed),
            "timed_max_port_distribution": _dist(timed),
            "timed_ports_lt_fixed_channels": len(wins),
            "timed_ports_eq_fixed_channels": sum(
                1 for row in rows if row["fixed_min"] is not None and row["fixed_min"] == row["timed_max_ports"]
            ),
            "timed_ports_gt_fixed_channels": sum(
                1 for row in rows if row["fixed_min"] is not None and row["timed_max_ports"] is not None and row["timed_max_ports"] > row["fixed_min"]
            ),
            "timed_ports_lt_fixed_examples": [
                {"rule": row["rule"], "fixed_min": row["fixed_min"],
                 "timed_max_ports": row["timed_max_ports"],
                 "timed_schedule": row["timed_schedule"],
                 "timed_union": row["timed_schedule_union"]}
                for row in rows
                if row["rule"] in wins[:8]
            ],
        }
    # Observation restriction comparisons against hidden endpoint events.
    restriction_comparisons = {}
    hidden_fixed = [row["fixed_min"] for row in rows_by_restriction["hidden"]]
    hidden_timed = [row["timed_max_ports"] for row in rows_by_restriction["hidden"]]
    for name in ["end_left", "end_right", "visible"]:
        restriction_comparisons[name] = {
            "fixed_vs_hidden": _cmp(
                [row["fixed_min"] for row in rows_by_restriction[name]], hidden_fixed
            ),
            "timed_ports_vs_hidden": _cmp(
                [row["timed_max_ports"] for row in rows_by_restriction[name]], hidden_timed
            ),
        }

    # Ring feedback sensor sweep (w=2, N=3, h=2) with context4_use cross-check.
    ring_rows = []
    ring_baseline_checks = 0
    ring_baseline_mismatches = 0
    ring_opt_checks = 0
    ring_opt_mismatches = 0
    for r in range(256):
        trajs = ring_trajectories([r] * 3, w, h)
        fx = min_fixed_sensors(trajs, w, h, HIDDEN_END_RESTRICTION)
        tm = timed_sensor_schedule_search(trajs, w, h, HIDDEN_END_RESTRICTION)
        base = c4.sensor_search(c4.ring_trajectories([r] * 3, [0, 1], h), w, h)[
            "exact_min_sensor_count"
        ]
        ring_baseline_checks += 1
        if base != fx["min_sensor_count"]:
            ring_baseline_mismatches += 1
        labels = [tr.x0 for tr in trajs]
        for opt_mask in fx["optimal_masks"][:1]:
            sigs = [
                trajectory_signature(tr, h, (opt_mask,) * (h + 1), HIDDEN_END_RESTRICTION)
                for tr in trajs
            ]
            ev = evaluate_signatures(trajs, sigs, labels)
            ring_opt_checks += len(trajs) * (h + 1)
            if not ev["valid"] or ev["ambiguous_label_pairs"] != 0:
                ring_opt_mismatches += 1
        ring_rows.append({
            "rule": r,
            "fixed_min": fx["min_sensor_count"],
            "fixed_optimal_masks": fx["optimal_masks"],
            "timed_max_ports": tm["min_max_ports"],
            "timed_schedule": tm["min_max_ports_schedule"],
            "context4_use_ring_grouped_min": base,
        })
    free_hidden_rows = rows_by_restriction["hidden"]
    ring_vs_free_fixed = _cmp(
        [row["fixed_min"] for row in ring_rows],
        [row["fixed_min"] for row in free_hidden_rows],
    )
    ring_vs_free_timed = _cmp(
        [row["timed_max_ports"] for row in ring_rows],
        [row["timed_max_ports"] for row in free_hidden_rows],
    )
    ring_sensor_wins = [
        {
            "rule": rr["rule"],
            "ring_fixed_min": rr["fixed_min"],
            "free_fixed_min": fr["fixed_min"],
            "ring_optimal_masks": rr["fixed_optimal_masks"],
        }
        for rr, fr in zip(ring_rows, free_hidden_rows)
        if rr["fixed_min"] is not None and fr["fixed_min"] is not None
        and rr["fixed_min"] < fr["fixed_min"]
    ]

    # Held-out w=3,h=2 free and ring sensor panel.
    wh, hh = 3, 2
    heldout_rows = []
    for env_name in ["free", "ring"]:
        for rest_name, rest in [
            ("hidden", HIDDEN_END_RESTRICTION),
            ("visible", ObservationRestriction()),
        ]:
            for r in HELDOUT_RULES:
                trajs = (
                    free_trajectories(r, wh, hh)
                    if env_name == "free"
                    else ring_trajectories([r] * 4, wh, hh)
                )
                fx = min_fixed_sensors(trajs, wh, hh, rest)
                tm = timed_sensor_schedule_search(trajs, wh, hh, rest)
                ind = min_individual_observations(trajs, wh, hh, rest)
                heldout_rows.append({
                    "rule": r,
                    "environment": env_name,
                    "restriction": rest_name,
                    "fixed_min": fx["min_sensor_count"],
                    "fixed_optimal_masks": fx["optimal_masks"],
                    "timed_max_ports": tm["min_max_ports"],
                    "timed_schedule": tm["min_max_ports_schedule"],
                    "individual_min": ind["min_individual_observations"],
                })
    heldout_summary = {}
    for env_name in ["free", "ring"]:
        for rest_name in ["hidden", "visible"]:
            sub = [
                row for row in heldout_rows
                if row["environment"] == env_name and row["restriction"] == rest_name
            ]
            heldout_summary[f"{env_name}_{rest_name}"] = {
                "fixed_min_distribution": _dist([row["fixed_min"] for row in sub]),
                "timed_max_port_distribution": _dist([row["timed_max_ports"] for row in sub]),
                "timed_ports_lt_fixed": sum(
                    1 for row in sub
                    if row["fixed_min"] is not None and row["timed_max_ports"] is not None
                    and row["timed_max_ports"] < row["fixed_min"]
                ),
                "individual_min_equals_timed_ports": sum(
                    1 for row in sub if row["individual_min"] == row["timed_max_ports"]
                ),
            }
    # Visible-vs-hidden pairs on held-out free env.
    heldout_hidden = {
        row["rule"]: row for row in heldout_rows
        if row["environment"] == "free" and row["restriction"] == "hidden"
    }
    heldout_visible = {
        row["rule"]: row for row in heldout_rows
        if row["environment"] == "free" and row["restriction"] == "visible"
    }
    heldout_visibility_cmp = _cmp(
        [heldout_visible[r]["fixed_min"] for r in HELDOUT_RULES],
        [heldout_hidden[r]["fixed_min"] for r in HELDOUT_RULES],
    )
    visible_witness_rule = next(
        (r for r in HELDOUT_RULES if heldout_visible[r]["fixed_min"] < heldout_hidden[r]["fixed_min"]),
        None,
    )

    # Named witnesses.
    rule_w = 51
    trajs_w = free_trajectories(rule_w, w, h)
    fx_w = min_fixed_sensors(trajs_w, w, h, HIDDEN_END_RESTRICTION)
    tm_w = timed_sensor_schedule_search(trajs_w, w, h, HIDDEN_END_RESTRICTION)
    sched_w = tm_w["min_max_ports_schedule"]
    sched_sigs = [
        trajectory_signature(tr, h, tuple(sched_w), HIDDEN_END_RESTRICTION)
        for tr in trajs_w
    ]
    sched_ev = evaluate_signatures(trajs_w, sched_sigs, [tr.x0 for tr in trajs_w])
    epochs = h + 1
    witness_timed_ports = {
        "rule": rule_w,
        "w": w,
        "h": h,
        "environment": "free_event_words",
        "restriction": "endpoints_hidden",
        "fixed_min_channels": fx_w["min_sensor_count"],
        "fixed_optimal_masks": fx_w["optimal_masks"],
        "timed_free_clock_min_max_ports": tm_w["min_max_ports"],
        "timed_schedule_masks": sched_w,
        "timed_schedule_union_channels": tm_w["min_max_ports_schedule_union"],
        "schedule_valid_unique_signatures": sched_ev["num_signatures"],
        "schedule_ambiguous_label_pairs": sched_ev["ambiguous_label_pairs"],
        "trajectory_count": len(trajs_w),
        "trajectory_epoch_observations_checked": len(trajs_w) * epochs,
        "explicit_clock_accounting": {
            "epochs_including_initial_and_terminal": epochs,
            "internal_phase_states": epochs,
            "internal_phase_state_bits": ceil_log2(epochs),
            "routing_schedule_entries": epochs * tm_w["min_max_ports"],
            "routing_schedule_bits_encoding_cell_index": epochs * tm_w["min_max_ports"] * ceil_log2(w + 1),
            "external_phase_port_events_including_initial": epochs,
            "external_phase_port_events_after_reset": h,
            "phase_labels": epochs,
            "phase_bits_per_event": ceil_log2(epochs),
            "clock_payload_bits_including_initial": epochs * ceil_log2(epochs),
            "clock_payload_bits_after_reset": h * ceil_log2(epochs),
        },
    }
    witness_visible = None
    if visible_witness_rule is not None:
        witness_visible = {
            "rule": visible_witness_rule,
            "w": wh,
            "h": hh,
            "environment": "free_event_words",
            "hidden_fixed_min": heldout_hidden[visible_witness_rule]["fixed_min"],
            "visible_fixed_min": heldout_visible[visible_witness_rule]["fixed_min"],
            "hidden_fixed_masks": heldout_hidden[visible_witness_rule]["fixed_optimal_masks"],
            "visible_fixed_masks": heldout_visible[visible_witness_rule]["fixed_optimal_masks"],
            "hidden_timed_max_ports": heldout_hidden[visible_witness_rule]["timed_max_ports"],
            "visible_timed_max_ports": heldout_visible[visible_witness_rule]["timed_max_ports"],
        }
    witness_ring_sensor = None
    if ring_sensor_wins:
        first = ring_sensor_wins[0]
        witness_ring_sensor = {
            **first,
            "w": w,
            "h": h,
            "ring_cells": 3,
            "ring_trajectory_count": 2 ** 3,
            "free_trajectory_count": len(free_trajectories(first["rule"], w, h)),
        }

    section = {
        "parameters": {"w": w, "h": h, "rules": 256, "heldout_w": wh, "heldout_h": hh},
        "free_sweeps": {
            name: {
                "rows": rows_by_restriction[name],
                "aggregate": agg_by_restriction[name],
                "restriction": _restriction_dict(restrictions[name]),
            }
            for name in restrictions
        },
        "restriction_comparisons": restriction_comparisons,
        "ring_sweep_w2_N3": {
            "rows": ring_rows,
            "ring_vs_free_fixed_channels": ring_vs_free_fixed,
            "ring_vs_free_timed_ports": ring_vs_free_timed,
            "ring_strict_sensor_wins": len(ring_sensor_wins),
            "ring_sensor_win_examples": ring_sensor_wins[:8],
            "context4_use_crosscheck": {
                "checks": ring_baseline_checks,
                "mismatches": ring_baseline_mismatches,
            },
        },
        "heldout_w3_h2": {
            "rows": heldout_rows,
            "summary": heldout_summary,
            "visibility_fixed_vs_hidden": heldout_visibility_cmp,
        },
        "witnesses": {
            "W_TIMED_SENSOR_PORTS": witness_timed_ports,
            "W_VISIBLE_END_EVENTS": witness_visible,
            "W_RING_SENSOR_FEEDBACK": witness_ring_sensor,
        },
        "verification": {
            "context4_use_free_crosscheck_checks": baseline_checks,
            "context4_use_free_crosscheck_mismatches": baseline_mismatches,
            "optimal_mask_signature_checks": opt_signature_checks,
            "optimal_mask_signature_mismatches": opt_signature_mismatches,
            "sensor_mask_evaluations": mask_evaluations,
            "ring_optimal_mask_signature_checks": ring_opt_checks,
            "ring_optimal_mask_signature_mismatches": ring_opt_mismatches,
            "ring_event_protocol_checked_separately": True,
        },
    }
    return section, {
        "free_baseline_mismatches": baseline_mismatches,
        "ring_baseline_mismatches": ring_baseline_mismatches,
        "opt_signature_mismatches": opt_signature_mismatches + ring_opt_mismatches,
        "ring_fixed_vs_free": ring_vs_free_fixed,
        "ring_sensor_win_examples": ring_sensor_wins[:3],
    }


# ---------------------------------------------------------------------------
# Adaptive event queries vs timed individual observations
# ---------------------------------------------------------------------------


def run_query_panel() -> Tuple[dict, dict]:
    w, h = 2, 2
    restrictions = {
        "hidden": HIDDEN_END_RESTRICTION,
        "end_left": ObservationRestriction(end_map=(0, 0, 1, 1)),
        "end_right": ObservationRestriction(end_map=(0, 1, 0, 1)),
        "visible": ObservationRestriction(),
    }
    rows_by_restriction: Dict[str, List[dict]] = {}
    aggregates: Dict[str, dict] = {}
    total_solver_states = 0
    for name, rest in restrictions.items():
        rows = []
        for r in range(256):
            trajs = free_trajectories(r, w, h)
            q = solve_min_queries_adaptive(trajs, w, h, rest)
            ind = min_individual_observations(trajs, w, h, rest)
            grp = min_fixed_sensors(trajs, w, h, rest)
            total_solver_states += q.states_explored
            rows.append({
                "rule": r,
                "adaptive_queries": q.min_queries,
                "individual_observations": ind["min_individual_observations"],
                "fixed_channels": grp["min_sensor_count"],
                "feasible": q.possible,
                "solver_states": q.states_explored,
            })
        rows_by_restriction[name] = rows
        adaptive = [row["adaptive_queries"] for row in rows]
        individual = [row["individual_observations"] for row in rows]
        grouped = [row["fixed_channels"] for row in rows]
        strict_adapt_lt_ind = [
            {"rule": row["rule"], "adaptive": row["adaptive_queries"],
             "individual": row["individual_observations"],
             "fixed_channels": row["fixed_channels"]}
            for row in rows
            if row["adaptive_queries"] is not None
            and row["individual_observations"] is not None
            and row["adaptive_queries"] < row["individual_observations"]
        ]
        aggregates[name] = {
            "adaptive_vs_individual": _cmp(adaptive, individual),
            "adaptive_vs_fixed_channels": _cmp(adaptive, grouped),
            "adaptive_query_distribution": _dist(adaptive),
            "individual_min_distribution": _dist(individual),
            "strict_adaptive_lt_individual_count": len(strict_adapt_lt_ind),
            "strict_examples": strict_adapt_lt_ind[:8],
        }
    hidden_rows = rows_by_restriction["hidden"]
    visibility_queries = {}
    for name in ["end_left", "end_right", "visible"]:
        visibility_queries[name] = {
            "adaptive_vs_hidden": _cmp(
                [row["adaptive_queries"] for row in rows_by_restriction[name]],
                [row["adaptive_queries"] for row in hidden_rows],
            ),
            "individual_vs_hidden": _cmp(
                [row["individual_observations"] for row in rows_by_restriction[name]],
                [row["individual_observations"] for row in hidden_rows],
            ),
        }

    # Held-out w=3,h=2 query/observation panel.
    wh, hh = 3, 2
    heldout_rows = []
    for name, rest in [
        ("hidden", HIDDEN_END_RESTRICTION),
        ("end_left", ObservationRestriction(end_map=(0, 0, 1, 1))),
        ("visible", ObservationRestriction()),
    ]:
        for r in HELDOUT_RULES:
            trajs = free_trajectories(r, wh, hh)
            q = solve_min_queries_adaptive(trajs, wh, hh, rest)
            ind = min_individual_observations(trajs, wh, hh, rest)
            grp = min_fixed_sensors(trajs, wh, hh, rest)
            heldout_rows.append({
                "rule": r,
                "restriction": name,
                "adaptive_queries": q.min_queries,
                "individual_observations": ind["min_individual_observations"],
                "fixed_channels": grp["min_sensor_count"],
                "solver_states": q.states_explored,
            })
    heldout_summary = {}
    for name in ["hidden", "end_left", "visible"]:
        sub = [row for row in heldout_rows if row["restriction"] == name]
        heldout_summary[name] = {
            "adaptive_vs_individual": _cmp(
                [row["adaptive_queries"] for row in sub],
                [row["individual_observations"] for row in sub],
            ),
            "adaptive_vs_fixed_channels": _cmp(
                [row["adaptive_queries"] for row in sub],
                [row["fixed_channels"] for row in sub],
            ),
            "strict_adaptive_lt_individual": [
                row for row in sub
                if row["adaptive_queries"] is not None
                and row["individual_observations"] is not None
                and row["adaptive_queries"] < row["individual_observations"]
            ][:5],
        }

    # Named rule-20 query witness.
    rw = 20
    X0 = (0, 1, 3, 4)
    witness_restrictions = {
        "hidden": HIDDEN_END_RESTRICTION,
        "end_left": ObservationRestriction(end_map=(0, 0, 1, 1)),
    }
    witness = {
        "rule": rw,
        "w": wh,
        "h": hh,
        "initial_states": list(X0),
        "environment": "free_event_words",
        "variants": {},
    }
    witness_verified = 0
    witness_mismatches = 0
    for name, rest in witness_restrictions.items():
        trajs = free_trajectories(rw, wh, hh, init_states=X0)
        q = solve_min_queries_adaptive(trajs, wh, hh, rest, want_policy=True)
        ind = min_individual_observations(trajs, wh, hh, rest)
        grp = min_fixed_sensors(trajs, wh, hh, rest)
        quota_results = {}
        for quota in [1, 2, 3]:
            rq = ObservationRestriction(
                visible_end=rest.visible_end,
                end_map=rest.end_map,
                read_quota_per_epoch=quota,
            )
            qq = solve_min_queries_adaptive(trajs, wh, hh, rq)
            quota_results[str(quota)] = {
                "possible": qq.possible,
                "min_queries": qq.min_queries,
                "solver_states": qq.states_explored,
            }
        witness_verified += q.verified_trajectories or 0
        witness_mismatches += q.verification_mismatches or 0
        witness["variants"][name] = {
            "restriction": _restriction_dict(rest),
            "adaptive_min_queries": q.min_queries,
            "adaptive_worst_case_reads_verified": q.max_queries_verified,
            "policy_node_count": q.policy_node_count,
            "policy_leaf_count": q.policy_leaf_count,
            "policy": q.policy,
            "policy_verified_trajectories": q.verified_trajectories,
            "policy_verification_mismatches": q.verification_mismatches,
            "trajectory_count": len(trajs),
            "individual_min": ind["min_individual_observations"],
            "individual_optimal_point_sets": ind["optimal_point_sets"][:3],
            "fixed_channels_min": grp["min_sensor_count"],
            "fixed_optimal_masks": grp["optimal_masks"],
            "read_quota_per_epoch": quota_results,
        }

    section = {
        "parameters": {"w": w, "h": h, "rules": 256, "heldout_w": wh, "heldout_h": hh},
        "free_sweeps": {
            name: {
                "rows": rows_by_restriction[name],
                "aggregate": aggregates[name],
                "restriction": _restriction_dict(restrictions[name]),
            }
            for name in restrictions
        },
        "visibility_comparisons": visibility_queries,
        "heldout_w3_h2": {
            "rows": heldout_rows,
            "summary": heldout_summary,
        },
        "witnesses": {"W_ADAPTIVE_QUERY": witness},
        "verification": {
            "solver_states_explored_free_sweep": total_solver_states,
            "witness_policy_trajectories_verified": witness_verified,
            "witness_policy_mismatches": witness_mismatches,
        },
    }
    return section, {
        "witness_verified": witness_verified,
        "witness_mismatches": witness_mismatches,
        "summary": aggregates,
    }


# ---------------------------------------------------------------------------
# Event actuator policies: online layered vs clock-free controller vs clairvoyant
# ---------------------------------------------------------------------------


def run_control_panel() -> Tuple[dict, dict]:
    from experiments.context4_use import core as c4

    w, h = 2, 2
    X0 = tuple(range(1 << w))
    observations = {
        "endpoints": observation_endpoints(w),
        "sensor0": observation_sensor_cells(w, [0]),
        "end_left": observation_endpoints(w, (0, 0, 1, 1), "end_left"),
    }
    free_rows = []
    by_obs_rows: Dict[str, List[dict]] = {k: [] for k in observations}
    verification_runs = 0
    verification_mismatches = 0
    clairvoyant_baseline_checks = 0
    clairvoyant_baseline_mismatches = 0
    for r in range(256):
        env = ControlEnvironment("free", (r,) * w, w, h, X0)
        cl = min_actuator_mask_clairvoyant(env)
        base = c4.actuator_search(
            r, w, h, [tuple(ALPHABET)] * h, list(X0), target=0
        )["exact_min_actuator_count"]
        clairvoyant_baseline_checks += 1
        if base != cl["min_actuator_count"]:
            clairvoyant_baseline_mismatches += 1
        for obs_name, obs in observations.items():
            lay = min_actuator_mask_layered(env, obs)
            k1 = min_actuator_mask_transducer_k1(env, obs)
            lay_v = None
            k1_v = None
            if lay["witness_policy"] is not None:
                lay_v = verify_layered_policy(lay["witness_policy"], env)
                verification_runs += lay_v["runs_verified"]
                verification_mismatches += lay_v["mismatches"]
            if k1["witness_policy"] is not None:
                k1_v = verify_transducer_policy(k1["witness_policy"], env)
                verification_runs += k1_v["runs_verified"]
                verification_mismatches += k1_v["mismatches"]
            row = {
                "rule": r,
                "observation": obs_name,
                "clairvoyant_min": cl["min_actuator_count"],
                "clairvoyant_optimal_masks": cl["optimal_masks"],
                "layered_min": lay["min_actuator_count"],
                "layered_optimal_masks": lay["optimal_masks"],
                "time_invariant_k1_min": k1["min_actuator_count"],
                "time_invariant_k1_optimal_masks": k1["optimal_masks"],
                "context4_use_free_clairvoyant_min": base,
                "layered_verified_runs": lay_v["runs_verified"] if lay_v else 0,
                "layered_mismatches": lay_v["mismatches"] if lay_v else 0,
                "k1_verified_runs": k1_v["runs_verified"] if k1_v else 0,
                "k1_mismatches": k1_v["mismatches"] if k1_v else 0,
            }
            free_rows.append(row)
            by_obs_rows[obs_name].append(row)
    free_summary = {}
    for obs_name, rows in by_obs_rows.items():
        clair = [row["clairvoyant_min"] for row in rows]
        layered = [row["layered_min"] for row in rows]
        k1 = [row["time_invariant_k1_min"] for row in rows]
        free_summary[obs_name] = {
            "clairvoyant_distribution": _dist(clair),
            "layered_distribution": _dist(layered),
            "time_invariant_k1_distribution": _dist(k1),
            "clairvoyant_vs_layered": _cmp(clair, layered),
            "layered_vs_k1": _cmp(layered, k1),
            "clairvoyant_lt_layered_examples": [
                {"rule": row["rule"], "clairvoyant": row["clairvoyant_min"],
                 "layered": row["layered_min"], "k1": row["time_invariant_k1_min"]}
                for row in rows if row["clairvoyant_min"] < row["layered_min"]
            ][:8],
            "layered_lt_k1_examples": [
                {"rule": row["rule"], "clairvoyant": row["clairvoyant_min"],
                 "layered": row["layered_min"], "k1": row["time_invariant_k1_min"]}
                for row in rows
                if row["layered_min"] is not None and row["time_invariant_k1_min"] is not None
                and row["layered_min"] < row["time_invariant_k1_min"]
            ][:8],
        }
    # Cross-observation comparisons: more informative observation cannot hurt.
    obs_cross = {
        "layered_endpoints_vs_sensor0": _cmp(
            [r["layered_min"] for r in by_obs_rows["endpoints"]],
            [r["layered_min"] for r in by_obs_rows["sensor0"]],
        ),
        "layered_end_left_vs_sensor0_equal": sum(
            1 for a, b in zip(by_obs_rows["end_left"], by_obs_rows["sensor0"])
            if a["layered_min"] == b["layered_min"]
        ),
    }

    # Ring feedback control sweep (w=2, N=3, h=2) + robust-B_t clairvoyant baseline.
    ring_rows = []
    ring_verification_runs = 0
    ring_verification_mismatches = 0
    ring_robust_layers = {}
    for r in range(256):
        envr = ControlEnvironment("ring", (r,) * w, w, h, X0, cell_rules=(r,) * 3)
        envf = ControlEnvironment("free", (r,) * w, w, h, X0)
        obs = observations["endpoints"]
        k1 = min_actuator_mask_transducer_k1(envr, obs)
        lay = min_actuator_mask_layered(envr, obs)
        free_k1 = min_actuator_mask_transducer_k1(envf, obs)
        free_lay = min_actuator_mask_layered(envf, obs)
        if k1["witness_policy"] is not None:
            v = verify_transducer_policy(k1["witness_policy"], envr)
            ring_verification_runs += v["runs_verified"]
            ring_verification_mismatches += v["mismatches"]
        if lay["witness_policy"] is not None:
            v = verify_layered_policy(lay["witness_policy"], envr)
            ring_verification_runs += v["runs_verified"]
            ring_verification_mismatches += v["mismatches"]
        renv = c4.ring_environment([r] * 3, [0, 1], h)
        robust = c4.actuator_search(
            r, w, h, renv["B"], list(X0), target=0
        )["exact_min_actuator_count"]
        if r < 8:
            ring_robust_layers[str(r)] = [list(bt) for bt in renv["B"]]
        ring_rows.append({
            "rule": r,
            "ring_k1_min": k1["min_actuator_count"],
            "ring_k1_optimal_masks": k1["optimal_masks"],
            "ring_layered_min": lay["min_actuator_count"],
            "ring_layered_optimal_masks": lay["optimal_masks"],
            "free_k1_min": free_k1["min_actuator_count"],
            "free_layered_min": free_lay["min_actuator_count"],
            "robust_context4_use_clairvoyant_min": robust,
        })
    ring_summary = {
        "ring_k1_vs_free_k1": _cmp(
            [r["ring_k1_min"] for r in ring_rows],
            [r["free_k1_min"] for r in ring_rows],
        ),
        "ring_layered_vs_free_layered": _cmp(
            [r["ring_layered_min"] for r in ring_rows],
            [r["free_layered_min"] for r in ring_rows],
        ),
        "ring_layered_vs_ring_k1": _cmp(
            [r["ring_layered_min"] for r in ring_rows],
            [r["ring_k1_min"] for r in ring_rows],
        ),
        "ring_k1_vs_robust_clairvoyant": _cmp(
            [r["ring_k1_min"] for r in ring_rows],
            [r["robust_context4_use_clairvoyant_min"] for r in ring_rows],
        ),
        "ring_layered_vs_robust_clairvoyant": _cmp(
            [r["ring_layered_min"] for r in ring_rows],
            [r["robust_context4_use_clairvoyant_min"] for r in ring_rows],
        ),
        "ring_k1_distribution": _dist([r["ring_k1_min"] for r in ring_rows]),
        "ring_layered_distribution": _dist([r["ring_layered_min"] for r in ring_rows]),
        "ring_k1_lt_free_examples": [
            {"rule": row["rule"], "ring_k1": row["ring_k1_min"],
             "free_k1": row["free_k1_min"],
             "ring_masks": row["ring_k1_optimal_masks"]}
            for row in ring_rows if row["ring_k1_min"] < row["free_k1_min"]
        ][:8],
        "ring_k1_gt_robust_examples": [
            {"rule": row["rule"], "ring_k1": row["ring_k1_min"],
             "robust_clairvoyant": row["robust_context4_use_clairvoyant_min"]}
            for row in ring_rows
            if row["ring_k1_min"] > row["robust_context4_use_clairvoyant_min"]
        ][:8],
        "robust_B_examples_rule0_to_7": ring_robust_layers,
    }

    # Named witnesses.
    # W_CLAIR: clairvoyant plan succeeds with one actuator; online layered cannot.
    env18 = ControlEnvironment("free", (18,) * w, w, h, X0)
    obs_ep = observations["endpoints"]
    cl18 = clairvoyant_mask_evaluation(env18, 0b01, want_plan=True)
    conflict18 = find_plan_noncausality_witness(env18, obs_ep, 0b01, cl18["plans"])
    plan_verified = 0
    plan_mismatches = 0
    for (x0, word), acts in cl18["plans"].items():
        x = x0
        for t, u in enumerate(acts):
            from .core import pin_step
            x = pin_step(env18.rules, w, x, word[t], 0b01, u)
        plan_verified += 1
        if x != 0:
            plan_mismatches += 1
    lay18 = min_actuator_mask_layered(env18, obs_ep)
    k1_18 = min_actuator_mask_transducer_k1(env18, obs_ep)
    lay18_mask1 = synthesize_layered_policy(env18, obs_ep, 0b01)
    lay18_policy = lay18["witness_policy"]
    lay18_v = verify_layered_policy(lay18_policy, env18) if lay18_policy else None
    witness_clair = {
        "rule": 18,
        "w": w,
        "h": h,
        "observation": obs_ep.name,
        "actuator_mask": 1,
        "mask_cells": [0],
        "clairvoyant_feasible": cl18["feasible"],
        "clairvoyant_covered_pairs": cl18["covered_pairs"],
        "clairvoyant_total_pairs": cl18["total_pairs"],
        "clairvoyant_plan_table_bits": cl18["plan_table_bits"],
        "clairvoyant_plan_entries_verified": plan_verified,
        "clairvoyant_plan_mismatches": plan_mismatches,
        "plan_noncausality": conflict18,
        "online_layered_mask1_possible": lay18_mask1["possible"],
        "online_layered_min_actuators": lay18["min_actuator_count"],
        "online_layered_optimal_masks": lay18["optimal_masks"],
        "online_layered_verify": lay18_v,
        "online_k1_min_actuators": k1_18["min_actuator_count"],
        "online_k1_optimal_masks": k1_18["optimal_masks"],
        "quantifier_note": "clairvoyant is forall(x0,word) exists(plan); online policy is exists(time-invariant-or-layered policy) forall(word)",
    }

    # W_CLOCK: free-clock layered needs 1 actuator; time-invariant K1 needs 2, K2 recovers with 1 bit.
    env1 = ControlEnvironment("free", (1,) * w, w, h, X0)
    witness_clock = {
        "rule": 1,
        "w": w,
        "h": h,
        "mask": 1,
        "mask_cells": [0],
        "observation_variants": {},
    }
    for obs_name in ["sensor0", "end_left"]:
        obs = observations[obs_name]
        lay = min_actuator_mask_layered(env1, obs)
        k1 = min_actuator_mask_transducer_k1(env1, obs)
        k2 = synthesize_transducer_policy(env1, obs, 0b01, max_states=2)
        lay_policy = lay["witness_policy"]
        k2_policy = k2["policy"]
        lay_v = verify_layered_policy(lay_policy, env1) if lay_policy else None
        k2_v = verify_transducer_policy(k2_policy, env1) if k2_policy else None
        if lay_policy is not None:
            rec_lay = replay_policy_event_record(lay_policy, env1, 0, (0, 0))
        else:
            rec_lay = None
        if k2_policy is not None:
            rec_k2 = replay_policy_event_record(k2_policy, env1, 0, (0, 0))
        else:
            rec_k2 = None
        witness_clock["observation_variants"][obs_name] = {
            "observation": obs.name,
            "observation_description": obs.description,
            "layered_min_actuators": lay["min_actuator_count"],
            "layered_optimal_masks": lay["optimal_masks"],
            "k1_min_actuators": k1["min_actuator_count"],
            "k1_optimal_masks": k1["optimal_masks"],
            "k2_possible": k2["possible"],
            "k2_search": k2["search"],
            "k2_verify": k2_v,
            "layered_policy": _serialize_policy(lay_policy, env1) if lay_policy else None,
            "layered_verify": lay_v,
            "k2_policy": _serialize_policy(k2_policy, env1) if k2_policy else None,
            "layered_event_record": rec_lay.as_dict() if rec_lay else None,
            "k2_event_record": rec_k2.as_dict() if rec_k2 else None,
        }

    # W_RING_FEEDBACK: coupled ring converges with 0 actuators; free needs 2.
    env_r6 = ControlEnvironment("ring", (6,) * w, w, h, X0, cell_rules=(6,) * 3)
    env_f6 = ControlEnvironment("free", (6,) * w, w, h, X0)
    ring6_k1 = min_actuator_mask_transducer_k1(env_r6, obs_ep)
    ring6_lay = min_actuator_mask_layered(env_r6, obs_ep)
    free6_k1 = min_actuator_mask_transducer_k1(env_f6, obs_ep)
    free6_lay = min_actuator_mask_layered(env_f6, obs_ep)
    free6_cl = min_actuator_mask_clairvoyant(env_f6)
    ring6_v = (
        verify_transducer_policy(ring6_k1["witness_policy"], env_r6)
        if ring6_k1["witness_policy"] is not None else None
    )
    global_trajs_r6 = []
    for g0 in range(8):
        g = g0
        xs = []
        for _ in range(h + 1):
            xs.append(g & 0b11)
            from .core import ring_step
            g = ring_step((6,) * 3, g)
        global_trajs_r6.append({"global0": g0, "block_states": xs})
    witness_ring_feedback = {
        "rule": 6,
        "w": w,
        "h": h,
        "ring_cells": 3,
        "initial_global_states": 8,
        "ring_event_k1_min_actuators": ring6_k1["min_actuator_count"],
        "ring_event_k1_optimal_masks": ring6_k1["optimal_masks"],
        "ring_event_layered_min_actuators": ring6_lay["min_actuator_count"],
        "ring_k1_verify": ring6_v,
        "free_event_k1_min_actuators": free6_k1["min_actuator_count"],
        "free_event_layered_min_actuators": free6_lay["min_actuator_count"],
        "free_clairvoyant_min_actuators": free6_cl["min_actuator_count"],
        "ring_block_trajectories": global_trajs_r6,
    }

    # W_RING_CLOCK: ring feedback partial observation still separates layered/K1/K2.
    env_r1 = ControlEnvironment("ring", (1,) * w, w, h, X0, cell_rules=(1,) * 3)
    obs_s0 = observations["sensor0"]
    r1_lay = min_actuator_mask_layered(env_r1, obs_s0)
    r1_k1 = min_actuator_mask_transducer_k1(env_r1, obs_s0)
    r1_k2 = synthesize_transducer_policy(env_r1, obs_s0, 0b01, max_states=2)
    r1_lay_v = verify_layered_policy(r1_lay["witness_policy"], env_r1) if r1_lay["witness_policy"] else None
    r1_k2_v = verify_transducer_policy(r1_k2["policy"], env_r1) if r1_k2["policy"] else None
    witness_ring_clock = {
        "rule": 1,
        "w": w,
        "h": h,
        "ring_cells": 3,
        "observation": obs_s0.name,
        "mask": 1,
        "ring_layered_min_actuators": r1_lay["min_actuator_count"],
        "ring_layered_optimal_masks": r1_lay["optimal_masks"],
        "ring_k1_min_actuators": r1_k1["min_actuator_count"],
        "ring_k1_optimal_masks": r1_k1["optimal_masks"],
        "ring_k2_possible": r1_k2["possible"],
        "ring_k2_search": r1_k2["search"],
        "ring_layered_verify": r1_lay_v,
        "ring_k2_verify": r1_k2_v,
        "ring_k2_policy": _serialize_policy(r1_k2["policy"], env_r1) if r1_k2["policy"] else None,
    }

    witness_verification_runs = 0
    witness_verification_mismatches = 0
    for v in [lay18_v, witness_clock["observation_variants"]["sensor0"]["layered_verify"],
              witness_clock["observation_variants"]["sensor0"]["k2_verify"],
              witness_clock["observation_variants"]["end_left"]["layered_verify"],
              witness_clock["observation_variants"]["end_left"]["k2_verify"],
              ring6_v, r1_lay_v, r1_k2_v]:
        if v is not None:
            witness_verification_runs += v["runs_verified"]
            witness_verification_mismatches += v["mismatches"]

    section = {
        "parameters": {
            "w": w, "h": h, "initial_states": list(X0), "target": 0,
            "free_rules": 256, "ring_cells": 3, "ring_rules": 256,
        },
        "free_sweep": {
            "rows": free_rows,
            "summary_by_observation": free_summary,
            "cross_observation": obs_cross,
        },
        "ring_feedback_sweep_w2_N3": {
            "rows": ring_rows,
            "summary": ring_summary,
        },
        "witnesses": {
            "W_CLAIRVOYANT_NONCAUSAL": witness_clair,
            "W_CLOCK_LAYERED_VS_K1": witness_clock,
            "W_RING_FEEDBACK_ACTUATION": witness_ring_feedback,
            "W_RING_CLOCK_LAYERED_VS_K1": witness_ring_clock,
        },
        "verification": {
            "context4_use_free_clairvoyant_checks": clairvoyant_baseline_checks,
            "context4_use_free_clairvoyant_mismatches": clairvoyant_baseline_mismatches,
            "free_policy_runs_verified": verification_runs,
            "free_policy_mismatches": verification_mismatches,
            "ring_policy_runs_verified": ring_verification_runs,
            "ring_policy_mismatches": ring_verification_mismatches,
            "witness_policy_runs_verified": witness_verification_runs,
            "witness_policy_mismatches": witness_verification_mismatches,
            "clairvoyant_plan_entries_verified": plan_verified,
            "clairvoyant_plan_mismatches": plan_mismatches,
        },
    }
    return section, {
        "free_summary": free_summary,
        "ring_summary": ring_summary,
        "mismatches": (
            verification_mismatches + ring_verification_mismatches
            + witness_verification_mismatches + plan_mismatches
            + clairvoyant_baseline_mismatches
        ),
        "witness_clock": witness_clock,
        "witness_ring_feedback": witness_ring_feedback,
    }


# ---------------------------------------------------------------------------
# Ring feedback event environment and timing/interface demo
# ---------------------------------------------------------------------------


def run_feedback_panel(sensor_aux: dict, control_aux: dict) -> Tuple[dict, dict]:
    hom_checks = 0
    hom_mismatches = 0
    for r in range(256):
        res = verify_ring_event_protocol([r] * 3, 2, 2)
        hom_checks += res["checks"]
        hom_mismatches += res["mismatches"]
    heldout_checks = 0
    heldout_mismatches = 0
    for r in HELDOUT_RULES:
        res = verify_ring_event_protocol([r] * 4, 3, 2)
        heldout_checks += res["checks"]
        heldout_mismatches += res["mismatches"]
    hetero_cases = [
        {"cell_rules": [30, 110, 90], "w": 2, "h": 2},
        {"cell_rules": [18, 45, 210, 7], "w": 2, "h": 2},
        {"cell_rules": [51, 204, 15, 102], "w": 3, "h": 2},
    ]
    hetero_results = []
    for case in hetero_cases:
        res = verify_ring_event_protocol(case["cell_rules"], case["w"], case["h"])
        hetero_results.append({**case, **res})

    # Event feedback trace example (rule 18, global state x=2, q=0).
    r, w, h = 18, 2, 2
    cell_rules = [r] * 3
    x, q = 2, 0
    rounds = []
    for t in range(h):
        x_next, q_next, b_emitted, e_emitted = ring_event_step(cell_rules, w, x, q)
        rounds.append({
            "epoch": t,
            "block_state_before": x,
            "exterior_state_before": q,
            "boundary_tick_event": b_emitted,
            "endpoint_event_emitted": e_emitted,
            "block_state_next": x_next,
            "exterior_state_next": q_next,
        })
        x, q = x_next, q_next
    boundary_pairs_m1 = sorted({3 * qv for qv in (0, 1)})

    section = {
        "ring_event_protocol_equivalence": {
            "homogeneous_w2_N3_h2_all_256_rules": {
                "checks": hom_checks, "mismatches": hom_mismatches,
            },
            "heldout_w3_N4_h2_16_rules": {
                "checks": heldout_checks, "mismatches": heldout_mismatches,
            },
            "heterogeneous_cases": hetero_results,
        },
        "boundary_alphabet_m1": boundary_pairs_m1,
        "event_feedback_trace_example": {
            "rule": r, "w": w, "N": 3, "h": h,
            "initial_block_state": 2, "initial_exterior_state": 0,
            "rounds": rounds,
        },
        "feedback_sensor_comparison": {
            "ring_vs_free_fixed_channels": sensor_aux["ring_fixed_vs_free"],
            "ring_sensor_win_examples": sensor_aux["ring_sensor_win_examples"],
        },
        "feedback_control_comparison": {
            "ring_k1_vs_free_k1": control_aux["ring_summary"]["ring_k1_vs_free_k1"],
            "ring_layered_vs_free_layered": control_aux["ring_summary"]["ring_layered_vs_free_layered"],
            "ring_layered_vs_ring_k1": control_aux["ring_summary"]["ring_layered_vs_ring_k1"],
            "ring_k1_vs_robust_clairvoyant": control_aux["ring_summary"]["ring_k1_vs_robust_clairvoyant"],
            "ring_layered_vs_robust_clairvoyant": control_aux["ring_summary"]["ring_layered_vs_robust_clairvoyant"],
        },
    }
    return section, {
        "ring_checks": hom_checks + heldout_checks + sum(r["checks"] for r in hetero_results),
        "ring_mismatches": hom_mismatches + heldout_mismatches + sum(r["mismatches"] for r in hetero_results),
    }


# ---------------------------------------------------------------------------
# Quotients: free-clock layered vs clock-free time-invariant vs explicit clock
# ---------------------------------------------------------------------------


def run_quotient_panel() -> Tuple[dict, dict]:
    sweeps = [
        ("free_w2_h2_all_256", 2, 2, tuple(range(256))),
        ("heldout_w3_h2_16", 3, 2, HELDOUT_RULES),
        ("free_w3_h1_all_256", 3, 1, tuple(range(256))),
        ("free_w4_h1_all_256", 4, 1, tuple(range(256))),
    ]
    sweep_results = {}
    total_replay_checks = 0
    total_replay_mismatches = 0
    total_transition_errors = 0
    total_output_errors = 0
    total_distinguish_failures = 0
    total_recovery_checks = 0
    total_recovery_mismatches = 0
    total_pairs = 0
    for name, w, h, rules in sweeps:
        rows = []
        for r in rules:
            lq = layered_quotient(r, w, h)
            ti = time_invariant_quotient(r, w, verification_horizon=h)
            rec = explicit_clock_recovery(lq, r, w, h)
            total_replay_checks += lq["replay_checks"] + ti["replay_checks"]
            total_replay_mismatches += lq["replay_mismatches"] + ti["replay_mismatches"]
            total_transition_errors += lq["transition_errors"] + ti["transition_errors"]
            total_output_errors += lq["output_errors"] + ti["output_errors"]
            total_distinguish_failures += ti["distinguish_failures"]
            total_pairs += ti["pair_count"]
            total_recovery_checks += (
                rec["external_phase_port"]["replay_checks"]
                + rec["internal_phase_state"]["replay_checks"]
            )
            if not rec["recovery_verified"]:
                total_recovery_mismatches += 1
            rows.append({
                "rule": r,
                "layered_class_counts": lq["class_counts"],
                "max_layered_classes": lq["max_class_count"],
                "free_clock_persistent_bits": lq["persistent_bits_free_clock"],
                "time_invariant_classes": ti["class_count"],
                "time_invariant_persistent_bits": ti["persistent_bits"],
                "refinement_iterations": ti["refinement_iterations"],
                "pair_count": ti["pair_count"],
                "max_distinguishing_word_length": ti["max_distinguishing_word_length"],
                "replay_checks": lq["replay_checks"] + ti["replay_checks"],
                "replay_mismatches": lq["replay_mismatches"] + ti["replay_mismatches"],
                "transition_errors": lq["transition_errors"] + ti["transition_errors"],
                "output_errors": lq["output_errors"] + ti["output_errors"],
                "distinguish_failures": ti["distinguish_failures"],
                "recovery_verified": rec["recovery_verified"],
            })
        max_lay = [row["max_layered_classes"] for row in rows]
        p_inf = [row["time_invariant_classes"] for row in rows]
        bit_lay = [row["free_clock_persistent_bits"] for row in rows]
        bit_inf = [row["time_invariant_persistent_bits"] for row in rows]
        strict_states = [
            {"rule": row["rule"], "layered_classes": row["layered_class_counts"],
             "time_invariant_classes": row["time_invariant_classes"]}
            for row in rows if row["time_invariant_classes"] > row["max_layered_classes"]
        ]
        bitgaps = [
            {"rule": row["rule"], "layered_classes": row["layered_class_counts"],
             "free_clock_bits": row["free_clock_persistent_bits"],
             "time_invariant_classes": row["time_invariant_classes"],
             "time_invariant_bits": row["time_invariant_persistent_bits"]}
            for row in rows
            if row["time_invariant_persistent_bits"] > row["free_clock_persistent_bits"]
        ]
        sweep_results[name] = {
            "w": w, "h": h, "rules": len(rules),
            "rows": rows if len(rules) <= 16 else None,
            "p_inf_vs_max_layered_classes": _cmp(p_inf, max_lay),
            "persistent_bits_vs_free_clock": _cmp(bit_inf, bit_lay),
            "strict_state_count_gap_count": len(strict_states),
            "strict_state_count_gap_examples": strict_states[:8],
            "bit_gap_count": len(bitgaps),
            "bit_gap_examples": bitgaps[:8],
        }

    # Observation restriction quotient panel (w=2,h=2, all rules).
    end_maps = {
        "identity": (0, 1, 2, 3),
        "end_left": (0, 0, 1, 1),
        "end_right": (0, 1, 0, 1),
        "constant": (0, 0, 0, 0),
    }
    restriction_panel = {}
    for name, em in end_maps.items():
        lay_dist = {}
        inf_dist = {}
        strict = 0
        replay_mismatches = 0
        errors = 0
        sample = None
        for r in range(256):
            lq = layered_quotient(r, 2, 2, end_map=em)
            ti = time_invariant_quotient(r, 2, end_map=em, verification_horizon=2)
            lay_dist[str(max(lq["class_counts"]))] = lay_dist.get(str(max(lq["class_counts"])), 0) + 1
            inf_dist[str(ti["class_count"])] = inf_dist.get(str(ti["class_count"]), 0) + 1
            if ti["class_count"] > max(lq["class_counts"]):
                strict += 1
            replay_mismatches += lq["replay_mismatches"] + ti["replay_mismatches"]
            errors += lq["transition_errors"] + lq["output_errors"] + ti["transition_errors"] + ti["output_errors"] + ti["distinguish_failures"]
            if r == 30:
                sample = {
                    "rule": 30,
                    "layered_class_counts": lq["class_counts"],
                    "time_invariant_classes": ti["class_count"],
                }
        restriction_panel[name] = {
            "end_map": list(em),
            "max_layered_class_distribution": {k: lay_dist[k] for k in sorted(lay_dist, key=int)},
            "time_invariant_class_distribution": {k: inf_dist[k] for k in sorted(inf_dist, key=int)},
            "p_inf_gt_max_layered_count": strict,
            "replay_mismatches": replay_mismatches,
            "errors": errors,
            "rule30_sample": sample,
        }

    # Named clock-gap witness rule 15, w=4, h=1.
    rq, wq, hq = 15, 4, 1
    lq = layered_quotient(rq, wq, hq)
    ti = time_invariant_quotient(rq, wq, verification_horizon=hq)
    rec = explicit_clock_recovery(lq, rq, wq, hq)
    witness_quotient_clock = {
        "rule": rq, "w": wq, "h": hq,
        "layered_class_counts": lq["class_counts"],
        "layered_pair_checks": lq["pair_checks"],
        "layered_distinguished_pairs": lq["distinguished_pairs"],
        "free_clock_persistent_bits": lq["persistent_bits_free_clock"],
        "time_invariant_classes": ti["class_count"],
        "time_invariant_persistent_bits": ti["persistent_bits"],
        "time_invariant_refinement_iterations": ti["refinement_iterations"],
        "time_invariant_pair_count": ti["pair_count"],
        "time_invariant_distinguish_failures": ti["distinguish_failures"],
        "time_invariant_max_distinguishing_word_length": ti["max_distinguishing_word_length"],
        "time_invariant_replay_checks": ti["replay_checks"],
        "time_invariant_replay_mismatches": ti["replay_mismatches"],
        "explicit_clock_recovery": rec,
        "comparison": {
            "free_clock_persistent_bits": lq["persistent_bits_free_clock"],
            "time_invariant_persistent_bits": ti["persistent_bits"],
            "external_phase_persistent_bits": rec["external_phase_port"]["persistent_state_bits"],
            "external_phase_clock_events_after_reset": rec["external_phase_port"]["clock_events_after_reset"],
            "external_phase_clock_events_including_initial": rec["external_phase_port"]["clock_events_including_initial"],
            "external_phase_payload_bits_after_reset": rec["external_phase_port"]["clock_payload_bits_after_reset"],
            "internal_phase_persistent_bits": rec["internal_phase_state"]["persistent_state_bits"],
            "internal_phase_exact_states": rec["internal_phase_state"]["exact_reachable_states"],
        },
    }

    section = {
        "sweeps": sweep_results,
        "observation_restriction_panel": restriction_panel,
        "witnesses": {"W_CLOCK_QUOTIENT_GAP": witness_quotient_clock},
        "verification": {
            "total_replay_checks": total_replay_checks,
            "total_replay_mismatches": total_replay_mismatches,
            "total_transition_errors": total_transition_errors,
            "total_output_errors": total_output_errors,
            "total_distinguish_failures": total_distinguish_failures,
            "total_pairs_checked": total_pairs,
            "total_recovery_replay_checks": total_recovery_checks,
            "total_recovery_mismatches": total_recovery_mismatches,
        },
    }
    return section, {
        "replay_mismatches": total_replay_mismatches,
        "transition_errors": total_transition_errors,
        "output_errors": total_output_errors,
        "distinguish_failures": total_distinguish_failures,
        "recovery_mismatches": total_recovery_mismatches,
    }


# ---------------------------------------------------------------------------
# Timing / wall-clock separation demo
# ---------------------------------------------------------------------------


def run_timing_demo(control_aux: dict) -> dict:
    w, h = 2, 2
    env = ControlEnvironment("free", (1,) * w, w, h, tuple(range(4)))
    obs_el = observation_endpoints(w, (0, 0, 1, 1), "end_left")
    lay_el = synthesize_layered_policy(env, obs_el, 0b01)["policy"]
    rec_el = replay_policy_event_record(lay_el, env, 0, (0, 0))
    obs_s0 = observation_sensor_cells(w, [0])
    lay_s0 = synthesize_layered_policy(env, obs_s0, 0b01)["policy"]
    rec_s0 = replay_policy_event_record(lay_s0, env, 0, (0, 0))
    n = rec_el.physical_event_count
    durations_a = [1] * n
    durations_b = [i + 1 for i in range(n)]
    wc_a = assign_wallclock_durations(rec_el, durations_a)
    wc_b = assign_wallclock_durations(rec_el, durations_b)
    identical = (
        wc_a["observed_output_events"] == wc_b["observed_output_events"]
        and wc_a["horizon_ticks"] == wc_b["horizon_ticks"]
    )
    return {
        "policy": "rule 1, free event words, mask cell 0, layered free-clock policy",
        "end_left_event_record": rec_el.as_dict(),
        "sensor0_event_record": rec_s0.as_dict(),
        "same_horizon_ticks": rec_el.horizon_ticks == rec_s0.horizon_ticks,
        "different_physical_event_counts": rec_el.physical_event_count != rec_s0.physical_event_count,
        "different_read_counts": rec_el.reads != rec_s0.reads,
        "wallclock_assignment_a": {
            "durations": durations_a,
            "total_wallclock": wc_a["total_wallclock"],
            "horizon_ticks": wc_a["horizon_ticks"],
        },
        "wallclock_assignment_b": {
            "durations": durations_b,
            "total_wallclock": wc_b["total_wallclock"],
            "horizon_ticks": wc_b["horizon_ticks"],
        },
        "identical_observed_behavior_under_different_durations": identical,
        "wallclock_modeled": False,
        "note": "event traces record order/horizon; assigning different positive per-event durations leaves behavior unchanged",
    }


# ---------------------------------------------------------------------------
# Main assembly, manifest, CLI
# ---------------------------------------------------------------------------


def build_results() -> dict:
    sensor_section, sensor_aux = run_sensor_panel()
    query_section, query_aux = run_query_panel()
    control_section, control_aux = run_control_panel()
    feedback_section, feedback_aux = run_feedback_panel(sensor_aux, control_aux)
    quotient_section, quotient_aux = run_quotient_panel()
    timing_demo = run_timing_demo(control_aux)

    verification_global = {
        "ring_event_protocol_checks": feedback_aux["ring_checks"],
        "ring_event_protocol_mismatches": feedback_aux["ring_mismatches"],
        "sensor_context4_use_free_crosscheck_checks": sensor_section["verification"]["context4_use_free_crosscheck_checks"],
        "sensor_context4_use_free_crosscheck_mismatches": sensor_section["verification"]["context4_use_free_crosscheck_mismatches"],
        "sensor_context4_use_ring_crosscheck_checks": sensor_section["ring_sweep_w2_N3"]["context4_use_crosscheck"]["checks"],
        "sensor_context4_use_ring_crosscheck_mismatches": sensor_section["ring_sweep_w2_N3"]["context4_use_crosscheck"]["mismatches"],
        "sensor_optimal_mask_signature_checks": sensor_section["verification"]["optimal_mask_signature_checks"],
        "sensor_optimal_mask_signature_mismatches": sensor_section["verification"]["optimal_mask_signature_mismatches"],
        "sensor_ring_optimal_mask_signature_checks": sensor_section["verification"]["ring_optimal_mask_signature_checks"],
        "sensor_ring_optimal_mask_signature_mismatches": sensor_section["verification"]["ring_optimal_mask_signature_mismatches"],
        "query_witness_policy_trajectories_verified": query_section["verification"]["witness_policy_trajectories_verified"],
        "query_witness_policy_mismatches": query_section["verification"]["witness_policy_mismatches"],
        "control_context4_use_free_clairvoyant_checks": control_section["verification"]["context4_use_free_clairvoyant_checks"],
        "control_context4_use_free_clairvoyant_mismatches": control_section["verification"]["context4_use_free_clairvoyant_mismatches"],
        "control_free_policy_runs_verified": control_section["verification"]["free_policy_runs_verified"],
        "control_free_policy_mismatches": control_section["verification"]["free_policy_mismatches"],
        "control_ring_policy_runs_verified": control_section["verification"]["ring_policy_runs_verified"],
        "control_ring_policy_mismatches": control_section["verification"]["ring_policy_mismatches"],
        "control_witness_policy_runs_verified": control_section["verification"]["witness_policy_runs_verified"],
        "control_witness_policy_mismatches": control_section["verification"]["witness_policy_mismatches"],
        "control_clairvoyant_plan_entries_verified": control_section["verification"]["clairvoyant_plan_entries_verified"],
        "control_clairvoyant_plan_mismatches": control_section["verification"]["clairvoyant_plan_mismatches"],
        "quotient_replay_checks": quotient_section["verification"]["total_replay_checks"],
        "quotient_replay_mismatches": quotient_section["verification"]["total_replay_mismatches"],
        "quotient_transition_errors": quotient_section["verification"]["total_transition_errors"],
        "quotient_output_errors": quotient_section["verification"]["total_output_errors"],
        "quotient_distinguish_failures": quotient_section["verification"]["total_distinguish_failures"],
        "quotient_pairs_checked": quotient_section["verification"]["total_pairs_checked"],
        "quotient_recovery_replay_checks": quotient_section["verification"]["total_recovery_replay_checks"],
        "quotient_recovery_mismatches": quotient_section["verification"]["total_recovery_mismatches"],
    }

    # Headline baseline comparisons.
    sensor_free_hidden = sensor_section["free_sweeps"]["hidden"]["aggregate"]
    control_free = control_section["free_sweep"]["summary_by_observation"]
    quotient_clock_gap = quotient_section["sweeps"]["free_w4_h1_all_256"]
    baseline_summary = {
        "sensor_fixed_channels_vs_timed_schedule_ports_hidden_free_w2h2": {
            "timed_ports_lt_fixed_count": sensor_free_hidden["timed_ports_lt_fixed_channels"],
            "timed_ports_eq_fixed_count": sensor_free_hidden["timed_ports_eq_fixed_channels"],
            "examples": sensor_free_hidden["timed_ports_lt_fixed_examples"][:2],
        },
        "sensor_endpoint_visibility_effect_w2h2": sensor_section["restriction_comparisons"],
        "sensor_ring_feedback_vs_free_fixed_channels": sensor_section["ring_sweep_w2_N3"]["ring_vs_free_fixed_channels"],
        "query_adaptive_vs_nonadaptive_timed_individual_w2h2": {
            name: query_section["free_sweeps"][name]["aggregate"]["adaptive_vs_individual"]
            for name in ["hidden", "end_left", "end_right", "visible"]
        },
        "control_clairvoyant_vs_online_layered_vs_clockfree_k1_free_w2h2": {
            name: {
                "clairvoyant_vs_layered": control_free[name]["clairvoyant_vs_layered"],
                "layered_vs_k1": control_free[name]["layered_vs_k1"],
            }
            for name in ["endpoints", "sensor0", "end_left"]
        },
        "control_ring_feedback_effects": control_section["ring_feedback_sweep_w2_N3"]["summary"],
        "quotient_clockfree_vs_free_clock_layered": {
            name: {
                "p_inf_vs_max_layered": data["p_inf_vs_max_layered_classes"],
                "persistent_bits_vs_free_clock": data["persistent_bits_vs_free_clock"],
                "bit_gap_count": data["bit_gap_count"],
            }
            for name, data in quotient_section["sweeps"].items()
        },
    }

    negative_results = {
        "no_sensor_channel_gain_from_clock_when_channels_fixed": (
            "Fixed sensor channels are time-invariant; timed schedules only reduce "
            "simultaneous read ports by reusing one port across epochs, which "
            "requires phase state or clock events (charged separately)."
        ),
        "no_clock_gap_for_w2_h2_event_quotient": (
            "For w=2, h=2 free boundary event words, the END event already reveals "
            "the full block state at epoch 0; layered max classes equal the "
            "time-invariant quotient (4=4) in all 256 rules."
        ),
        "no_adaptive_query_gain_for_full_initial_set_w2h2": (
            "Across the w=2,h=2 full initial-state query sweep adaptive READ-event "
            "count equals nonadaptive individual observation count in the swept cases; "
            "strict gains require restricted initial sets or coarsened/hidden END events "
            "(see rule-20 witness)."
        ),
        "clairvoyant_plan_is_not_a_causal_event_policy": (
            "The clairvoyant plan baseline can use fewer actuators than any causal "
            "event policy; explicit plan-action conflicts on identical observation "
            "histories are recorded in W_CLAIRVOYANT_NONCAUSAL."
        ),
        "robust_ring_B_t_clairvoyant_baseline_is_neither_lower_nor_upper_for_causal_ring": (
            "Coupled ring feedback restricts boundary event sequences beyond an "
            "independent robust layer alphabet, so ring event policies can beat the "
            "robust clairvoyant baseline (9/256 rules), while clairvoyance can beat "
            "causal ring policies in other rules; no single baseline dominates."
        ),
        "finite_sizes_only": (
            "All sweeps are w<=4, h<=2, N<=4 (plus bounded witness sizes); no "
            "scaling exponent or asymptotic claim is made."
        ),
    }

    return {
        "lane": "round7b-lane2-observe",
        "model": {
            "interface_events": [
                "READ(i) -> VALUE(i,v) sensor request/response",
                "WRITE(i,v) actuator override event before TICK",
                "READY handshake then TICK(b) explicit CA step event",
                "END(e) endpoint output event after reset and each TICK",
                "PHASE(t) optional explicit clock port event",
            ],
            "horizon": "number of TICK events, not wall-clock time",
            "wallclock_modeled": False,
            "no_free_time_index": "region transition function is time-invariant; policies/quotients must use event history or charged state/clock",
        },
        "parameters": PARAMS,
        "event_interface_demo": timing_demo,
        "sensors": sensor_section,
        "queries": query_section,
        "control": control_section,
        "feedback": feedback_section,
        "quotients": quotient_section,
        "verification_global": verification_global,
        "baseline_comparison_summary": baseline_summary,
        "negative_results_and_limits": negative_results,
    }


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_outputs() -> dict:
    here = Path(__file__).resolve().parent
    results = build_results()
    results_path = here / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path.write_text(text, encoding="utf-8")
    source_names = ["core.py", "observation.py", "control.py", "quotients.py", "run_experiments.py"]
    manifest = {
        "lane": "round7b-lane2-observe",
        "results_file": "results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": results_path.stat().st_size,
        "source_sha256": {name: sha256_file(here / name) for name in source_names},
    }
    (here / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


if __name__ == "__main__":
    manifest = write_outputs()
    print(json.dumps(manifest, indent=2, sort_keys=True))
