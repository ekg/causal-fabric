"""Contextual grouped sensor placement, exact small solutions, and baselines.

Task definitions
----------------
Given a region R and environment E (coupled finite-state boundary generator),
a sensor subset S observes the projection of the current block state onto S at
every layer t=0..T.  A sensor location is charged once for its whole trace
(grouped cost).  Two tasks are supported:

* ``identify``: distinguish every initial region state x0 in the initial set.
  Under a nondeterministic environment, the set of possible sensor traces for
  each x0 must be disjoint from the trace sets of all other x0.
* ``target``: predict a declared terminal target value ``target_fn(x_T,q_T)``
  for every allowed trajectory; no sensor trace may be compatible with two
  different target values.

Exact minimum grouped sensors is computed by exhaustive subset enumeration
for small w.  Greedy baselines (trace count, unresolved-pair reduction,
entropy, target-ambiguity reduction) are computed separately.  Individual
spacetime observations are a separate baseline and are counted per bit.
Interface/preprocessing table sizes and runtime sensor reads are reported
separately from the sensor count.
"""

from __future__ import annotations

import math
from itertools import combinations

from .systems import (
    CoupledEnvironment,
    ceil_log2,
    coupled_trajectories,
    environment_interface_metrics,
    sensor_projection,
)


def trajectory_signature(traj: dict, sensor_mask: int) -> tuple[int, ...]:
    return tuple(sensor_projection(x, sensor_mask) for x in traj["states"])


def _task_labels(
    trajectories: list[dict], task: str, target_fn
) -> list:
    if task == "identify":
        return [tr["x0"] for tr in trajectories]
    if task == "target":
        if target_fn is None:
            raise ValueError("target task requires target_fn")
        return [
            target_fn(tr["states"][-1], tr["qs"][-1]) for tr in trajectories
        ]
    raise ValueError(f"unknown task {task!r}")


def evaluate_sensor_mask(
    trajectories: list[dict],
    sensor_mask: int,
    task: str = "identify",
    target_fn=None,
) -> dict:
    """Exact validity and diagnostics for a sensor subset on all trajectories."""
    labels = _task_labels(trajectories, task, target_fn)
    groups: dict[tuple[int, ...], set] = {}
    for tr, label in zip(trajectories, labels):
        sig = trajectory_signature(tr, sensor_mask)
        groups.setdefault(sig, set()).add(label)
    if task == "identify":
        valid = all(len(v) <= 1 for v in groups.values())
        ambiguous_pairs = 0
        for v in groups.values():
            n = len(v)
            ambiguous_pairs += n * (n - 1) // 2
    else:
        valid = all(len(v) <= 1 for v in groups.values())
        # Count trajectory pairs sharing a trace but with different targets.
        by_sig: dict[tuple[int, ...], list] = {}
        for tr, label in zip(trajectories, labels):
            by_sig.setdefault(trajectory_signature(tr, sensor_mask), []).append(label)
        ambiguous_pairs = 0
        for vals in by_sig.values():
            for i in range(len(vals)):
                for j in range(i + 1, len(vals)):
                    if vals[i] != vals[j]:
                        ambiguous_pairs += 1
    num_traces = len(groups)
    entropy = 0.0
    if trajectories:
        counts: dict[tuple[int, ...], int] = {}
        for tr in trajectories:
            sig = trajectory_signature(tr, sensor_mask)
            counts[sig] = counts.get(sig, 0) + 1
        n_tr = len(trajectories)
        entropy = math.log2(n_tr) - sum(
            c * math.log2(c) for c in counts.values()
        ) / n_tr
    return {
        "valid": valid,
        "num_traces": num_traces,
        "ambiguous_pairs": ambiguous_pairs,
        "entropy_bits": entropy,
        "trace_groups": groups,
    }


def _mask_from_cells(cells) -> int:
    mask = 0
    for c in cells:
        mask |= 1 << c
    return mask


def exact_min_sensors(
    env: CoupledEnvironment,
    horizon: int,
    library_cells: list[int] | tuple[int, ...] | None = None,
    task: str = "identify",
    target_fn=None,
    initial_states=None,
    trajectories: list[dict] | None = None,
) -> dict:
    """Exhaustive minimum grouped sensor count over all subsets of library."""
    w = env.w
    if library_cells is None:
        library_cells = tuple(range(w))
    library_cells = tuple(sorted(set(library_cells)))
    if trajectories is None:
        trajectories = coupled_trajectories(
            env, horizon, initial_states=initial_states
        )
    subsets_checked = 0
    all_valid: list[tuple[tuple[int, ...], dict]] = []
    min_cost = None
    optimal_sets: list[tuple[int, ...]] = []
    for k in range(len(library_cells) + 1):
        if min_cost is not None:
            break
        for cells in combinations(library_cells, k):
            subsets_checked += 1
            mask = _mask_from_cells(cells)
            ev = evaluate_sensor_mask(trajectories, mask, task, target_fn)
            if ev["valid"]:
                all_valid.append((cells, ev))
                if min_cost is None:
                    min_cost = k
                    optimal_sets.append(cells)
    if min_cost is None:
        # Continue collecting valid sets at larger sizes if none found above?
        # The loop above already checked all sizes; invalid if none.
        pass
    # Recompute optimal sets exactly (the loop stops at first size with valid;
    # collect all valid sets of that size).
    if min_cost is not None:
        optimal_sets = [
            cells for cells, _ in all_valid if len(cells) == min_cost
        ]
    return {
        "environment": env.name,
        "rule": env.rule,
        "w": w,
        "horizon": horizon,
        "task": task,
        "library_cells": list(library_cells),
        "trajectory_count": len(trajectories),
        "subsets_checked": subsets_checked,
        "possible": min_cost is not None,
        "min_sensor_count": min_cost,
        "optimal_sets": [list(s) for s in optimal_sets],
        "optimal_masks": [_mask_from_cells(s) for s in optimal_sets],
    }


def sensor_greedy_baseline(
    env: CoupledEnvironment,
    horizon: int,
    library_cells: list[int] | tuple[int, ...] | None = None,
    task: str = "identify",
    target_fn=None,
    initial_states=None,
    score: str = "traces",
    trajectories: list[dict] | None = None,
) -> dict:
    """Greedy sensor selector using a declared cheap score."""
    w = env.w
    if library_cells is None:
        library_cells = tuple(range(w))
    library_cells = tuple(sorted(set(library_cells)))
    if trajectories is None:
        trajectories = coupled_trajectories(
            env, horizon, initial_states=initial_states
        )
    chosen: list[int] = []
    remaining = list(library_cells)
    if score == "traces":
        def key(ev):
            return (ev["num_traces"], -ev["ambiguous_pairs"], -len(chosen))
    elif score == "pairs":
        def key(ev):
            return (-ev["ambiguous_pairs"], ev["num_traces"], -len(chosen))
    elif score == "entropy":
        def key(ev):
            return (ev["entropy_bits"], ev["num_traces"], -len(chosen))
    else:
        raise ValueError(f"unknown greedy score {score!r}")
    while True:
        ev = evaluate_sensor_mask(
            trajectories, _mask_from_cells(chosen), task, target_fn
        )
        if ev["valid"]:
            break
        if not remaining:
            break
        best_cell = None
        best_key = None
        for cell in remaining:
            cand = chosen + [cell]
            cand_ev = evaluate_sensor_mask(
                trajectories, _mask_from_cells(cand), task, target_fn
            )
            k = key(cand_ev)
            if best_key is None or k > best_key:
                best_key = k
                best_cell = cell
        chosen.append(best_cell)
        remaining.remove(best_cell)
    final_ev = evaluate_sensor_mask(
        trajectories, _mask_from_cells(chosen), task, target_fn
    )
    return {
        "score": score,
        "selected_cells": chosen,
        "sensor_mask": _mask_from_cells(chosen),
        "cost": len(chosen),
        "valid": final_ev["valid"],
        "num_traces": final_ev["num_traces"],
        "ambiguous_pairs": final_ev["ambiguous_pairs"],
    }


def min_individual_observations(
    env: CoupledEnvironment,
    horizon: int,
    task: str = "identify",
    target_fn=None,
    initial_states=None,
    trajectories: list[dict] | None = None,
) -> dict:
    """Exhaustive minimum individual (layer, cell) observation bits."""
    w = env.w
    if trajectories is None:
        trajectories = coupled_trajectories(
            env, horizon, initial_states=initial_states
        )
    points = [
        (t, cell) for t in range(horizon + 1) for cell in range(w)
    ]
    labels = _task_labels(trajectories, task, target_fn)
    # Precompute bit values of all points for each trajectory.
    matrix = []
    for tr in trajectories:
        bits = []
        for t, cell in points:
            bits.append((tr["states"][t] >> cell) & 1)
        matrix.append(bits)
    subsets_checked = 0
    for k in range(1, len(points) + 1):
        for idx in combinations(range(len(points)), k):
            subsets_checked += 1
            groups: dict[tuple[int, ...], set] = {}
            for bits, label in zip(matrix, labels):
                sig = tuple(bits[i] for i in idx)
                groups.setdefault(sig, set()).add(label)
            if all(len(v) <= 1 for v in groups.values()):
                return {
                    "possible": True,
                    "min_individual_observations": k,
                    "example_points": [list(points[i]) for i in idx],
                    "subsets_checked": subsets_checked,
                    "trajectory_count": len(trajectories),
                }
    return {
        "possible": False,
        "min_individual_observations": None,
        "example_points": None,
        "subsets_checked": subsets_checked,
        "trajectory_count": len(trajectories),
    }


def sensor_trace_table(
    env: CoupledEnvironment,
    horizon: int,
    sensor_mask: int,
    task: str = "identify",
    target_fn=None,
    initial_states=None,
    trajectories: list[dict] | None = None,
) -> list[dict]:
    """Explicit trace -> labels table for a sensor subset (JSON-safe)."""
    if trajectories is None:
        trajectories = coupled_trajectories(
            env, horizon, initial_states=initial_states
        )
    labels = _task_labels(trajectories, task, target_fn)
    groups: dict[tuple[int, ...], dict] = {}
    for tr, label in zip(trajectories, labels):
        sig = trajectory_signature(tr, sensor_mask)
        rec = groups.setdefault(sig, {"x0s": set(), "targets": set(), "count": 0})
        rec["x0s"].add(tr["x0"])
        rec["targets"].add(label)
        rec["count"] += 1
    out = []
    for sig in sorted(groups):
        rec = groups[sig]
        out.append(
            {
                "trace": list(sig),
                "x0s": sorted(rec["x0s"]),
                "targets": sorted(rec["targets"], key=lambda v: (str(type(v)), repr(v))),
                "trajectory_count": rec["count"],
            }
        )
    return out


def sensor_resource_metrics(
    env: CoupledEnvironment,
    horizon: int,
    sensor_mask: int,
    task: str,
    trajectories: list[dict],
    exact_result: dict,
    target_fn=None,
    individual_result: dict | None = None,
) -> dict:
    """Grouped sensor cost plus separate interface/preprocessing/runtime tables."""
    sensor_cells = [i for i in range(env.w) if (sensor_mask >> i) & 1]
    ev = evaluate_sensor_mask(trajectories, sensor_mask, task, target_fn)
    trace_entries = len(ev["trace_groups"])
    trace_key_bits = (horizon + 1) * len(sensor_cells)
    label_count = 1 << env.w if task == "identify" else 2
    label_bits = ceil_log2(label_count)
    trace_table_bits = trace_entries * (trace_key_bits + label_bits)
    # State -> sensor projection interface map over all states of the block.
    state_count = 1 << env.w
    sensor_map_bits = state_count * len(sensor_cells)
    return {
        "cost_unit": "number of grouped sensor locations (trace charged once)",
        "grouped_sensor_count": len(sensor_cells),
        "optimal_sets": exact_result["optimal_sets"],
        "individual_observation_baseline": individual_result,
        "full_sensor_baseline": {
            "sensor_count": env.w,
            "trace_bits_observed": (horizon + 1) * env.w,
        },
        "interface_and_preprocessing": {
            **environment_interface_metrics(env),
            "sensor_state_projection_table_entries": state_count,
            "sensor_state_projection_table_bits": sensor_map_bits,
            "trace_decision_table_entries": trace_entries,
            "trace_decision_table_bits": trace_table_bits,
            "preprocessing_trajectories_enumerated": len(trajectories),
            "preprocessing_subsets_checked": exact_result["subsets_checked"],
        },
        "runtime": {
            "sensor_bits_read_per_step": len(sensor_cells),
            "trace_bits_per_trajectory": trace_key_bits,
            "trace_decision_lookups_per_trajectory": 1,
        },
    }


def compare_sensor_environments(
    rule: int,
    w: int,
    horizon: int,
    env_names: tuple[str, ...] | list[str],
    task: str = "identify",
    target_cell: int | None = None,
    library_cells=None,
    initial_states=None,
) -> dict:
    """Exhaustive exact sensor optima across a list of environments."""
    from .systems import make_named_environment

    results = {}
    for name in env_names:
        env = make_named_environment(rule, w, name)
        target_fn = (
            (lambda x, q, c=target_cell: (x >> c) & 1)
            if task == "target"
            else None
        )
        res = exact_min_sensors(
            env,
            horizon,
            library_cells=library_cells,
            task=task,
            target_fn=target_fn,
            initial_states=initial_states,
        )
        results[name] = {
            "min_sensor_count": res["min_sensor_count"],
            "optimal_sets": res["optimal_sets"],
            "possible": res["possible"],
        }
    # Summarize rules where optimal sets differ between environments.
    names = list(results)
    differences = []
    unique_differences = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            sa = results[a]["optimal_sets"]
            sb = results[b]["optimal_sets"]
            if sa != sb:
                differences.append([a, b])
                if (
                    len(sa) == 1
                    and len(sb) == 1
                    and sa[0] != sb[0]
                    and results[a]["min_sensor_count"]
                    == results[b]["min_sensor_count"]
                ):
                    unique_differences.append([a, b])
    return {
        "rule": rule,
        "w": w,
        "horizon": horizon,
        "task": task,
        "target_cell": target_cell,
        "per_environment": results,
        "env_pairs_with_different_optimal_sets": differences,
        "env_pairs_with_unique_same_cost_different_sets": unique_differences,
    }
