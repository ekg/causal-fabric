"""Evaluation helpers for unknown/adaptive environment finite games."""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Optional, Sequence

from experiments.r5b_unknown_env import games, model

QUERY_OBJECTIVES = {
    "minimax_active_table": (
        "task_active_table_bits_worst",
        "queries_worst",
        "library_total_bits",
        "task_persistent_bits_worst",
        "runtime_total_ops_worst",
    ),
    "expected_active_table": (
        "task_active_table_bits_expected",
        "queries_expected",
        "library_total_bits",
        "task_persistent_bits_worst",
        "task_active_table_bits_worst",
    ),
    "minimax_persistent": (
        "task_persistent_bits_worst",
        "queries_worst",
        "task_active_table_bits_worst",
        "library_total_bits",
    ),
    "expected_persistent": (
        "task_persistent_bits_expected",
        "queries_expected",
        "task_active_table_bits_expected",
        "library_total_bits",
    ),
    "min_library_total_bits": (
        "library_total_bits",
        "queries_worst",
        "queries_expected",
        "task_persistent_bits_worst",
        "task_active_table_bits_worst",
    ),
    "minimax_runtime_ops": (
        "runtime_total_ops_worst",
        "queries_worst",
        "task_active_table_bits_worst",
        "library_total_bits",
    ),
    "expected_runtime_ops": (
        "runtime_total_ops_expected",
        "queries_expected",
        "task_active_table_bits_expected",
        "library_total_bits",
    ),
}

SENSOR_OBJECTIVES = {
    "minimax_active_table": (
        "task_active_table_bits_worst",
        "sensor_count",
        "library_total_bits",
        "task_persistent_bits_worst",
        "runtime_total_ops_worst",
    ),
    "expected_active_table": (
        "task_active_table_bits_expected",
        "sensor_count",
        "library_total_bits",
        "task_persistent_bits_worst",
    ),
    "minimax_persistent": (
        "task_persistent_bits_worst",
        "sensor_count",
        "task_active_table_bits_worst",
        "library_total_bits",
    ),
    "expected_persistent": (
        "task_persistent_bits_expected",
        "sensor_count",
        "task_active_table_bits_expected",
        "library_total_bits",
    ),
    "min_library_total_bits": (
        "library_total_bits",
        "sensor_count",
        "task_persistent_bits_worst",
        "task_active_table_bits_worst",
    ),
    "min_sensor_count": (
        "sensor_count",
        "library_total_bits",
        "task_active_table_bits_worst",
        "task_persistent_bits_worst",
    ),
    "min_sensor_count_full_id": (
        "sensor_count",
        "library_total_bits",
        "sensor_observation_bits_per_run",
        "task_active_table_bits_worst",
    ),
    "minimax_runtime_ops": (
        "runtime_total_ops_worst",
        "sensor_count",
        "sensor_read_rounds",
        "library_total_bits",
    ),
    "expected_runtime_ops": (
        "runtime_total_ops_expected",
        "sensor_count",
        "library_total_bits",
        "task_active_table_bits_expected",
    ),
}

MINIMAX_VECTOR = (
    "queries_worst",
    "task_persistent_bits_worst",
    "task_active_table_bits_worst",
    "library_total_bits",
    "runtime_total_ops_worst",
)
EXPECTED_VECTOR = (
    "queries_expected",
    "task_persistent_bits_expected",
    "task_active_table_bits_expected",
    "library_total_bits",
    "runtime_total_ops_expected",
)
SENSOR_MINIMAX_VECTOR = (
    "sensor_count",
    "task_persistent_bits_worst",
    "task_active_table_bits_worst",
    "library_total_bits",
    "runtime_total_ops_worst",
)
SENSOR_EXPECTED_VECTOR = (
    "sensor_count",
    "task_persistent_bits_expected",
    "task_active_table_bits_expected",
    "library_total_bits",
    "runtime_total_ops_expected",
)


def brief(policy: dict) -> dict:
    keys = [
        "kind",
        "name",
        "leaf_count",
        "leaves",
        "selector_bits",
        "leaf_persistent_bits_max",
        "task_persistent_bits_worst",
        "task_persistent_bits_expected",
        "task_active_table_bits_worst",
        "task_active_table_bits_expected",
        "task_runtime_stored_bits_worst",
        "task_runtime_stored_bits_expected",
        "task_full_description_bits_worst",
        "library_total_bits",
        "leaf_active_table_bits_sum",
        "queries_worst",
        "queries_expected",
        "query_protocol_bits",
        "sensor_count",
        "sensor_mask",
        "sensor_mask_index",
        "sensor_mask_bits",
        "sensor_observation_bits_per_run",
        "sensor_decoder_bits",
        "sensor_protocol_bits",
        "sensor_read_rounds",
        "protocol_bits_total",
        "identification_ops_worst",
        "identification_ops_expected",
        "runtime_task_lookups",
        "runtime_selection_lookups",
        "runtime_total_ops_worst",
        "runtime_total_ops_expected",
        "preprocessing_transitions_sum_leaves",
        "preprocessing_transitions_max_leaf",
        "verification_ok",
    ]
    out = {k: policy[k] for k in keys if k in policy}
    if "sensor_mask_index" in policy:
        out["sensor_mask_index"] = policy["sensor_mask_index"]
    return out


def _best(policies: Sequence[dict], fields: Sequence[str]) -> Optional[dict]:
    return games.min_by_objective(policies, fields)


def evaluate_family(
    family: games.Family,
    *,
    include_belief: bool = True,
    metadata: Optional[dict] = None,
) -> dict:
    family.validate()
    lc = games.LeafCache(family)
    robust = games.robust_policy(family, lc)
    clairvoyant = games.clairvoyant_benchmark(family, lc)
    env_state_bits = max((env.env_state_bits for env in family.envs), default=0)
    full_state = model.full_state_baseline(family.region, env_state_bits=env_state_bits)

    result: dict = {
        "family": {
            "name": family.name,
            "description": family.description,
            "m": family.m,
            "h": family.h,
            "region": {
                "name": family.region.name,
                "n_states": family.region.n_states,
                "alphabet_size": family.region.alphabet_size,
                "h": family.region.h,
                "init_states": list(family.region.init_states),
                "output_bits": family.region.output_bits,
                "payload_bits": family.region.payload_bits,
                "final_interior": family.region.final_interior,
                "state_bits": family.region.state_bits(),
                "full_state_eval_per_step": family.region.full_state_eval_per_step,
            },
            "envs": [
                {
                    "name": env.name,
                    "B": [list(bt) for bt in env.B],
                    "schedule_interface_bits": model.schedule_interface_bits(
                        env.B, family.region.alphabet_size
                    ),
                    "declared_interface_bits": env.interface_bits,
                    "env_state_bits": env.env_state_bits,
                }
                for env in family.envs
            ],
            "prior": [
                {"exact": model.rational_str(p), "float": float(p)}
                for p in family.prior
            ],
            "queries": [
                {"name": q.name, "outcomes": list(q.outcomes)} for q in family.queries
            ],
            "sensors": [
                {"name": s.name, "outcomes": list(s.outcomes)} for s in family.sensors
            ],
            "family_interface_bits": family.family_interface_bits(),
        },
        "metadata": dict(metadata or {}),
        "robust": games.summarize_policy(robust),
        "clairvoyant": games.summarize_policy(clairvoyant),
        "full_state_baseline": full_state,
    }

    # Query game.
    if family.queries:
        trees, enum_info = games.enumerate_query_trees(family)
        qpols = [games.query_tree_policy(family, lc, t) for t in trees]
        best_q = {}
        for name, fields in QUERY_OBJECTIVES.items():
            p = _best(qpols, fields)
            if p is not None:
                best_q[name] = games.summarize_policy(p, include_tree=True)
                best_q[name]["objective_fields"] = list(fields)
        full_id = [p for p in qpols if p["leaf_count"] == family.m]
        partial = [p for p in qpols if 1 < p["leaf_count"] < family.m]
        informative = [p for p in qpols if p["queries_worst"] > 0]
        if family.m == 1:
            full_id = qpols
        best_q["min_library_informative_query"] = (
            games.summarize_policy(
                _best(
                    informative,
                    (
                        "library_total_bits",
                        "queries_worst",
                        "queries_expected",
                        "task_active_table_bits_worst",
                    ),
                ),
                include_tree=True,
            )
            if informative
            else None
        )
        best_q["min_active_informative_query"] = (
            games.summarize_policy(
                _best(
                    informative,
                    (
                        "task_active_table_bits_worst",
                        "queries_worst",
                        "library_total_bits",
                    ),
                ),
                include_tree=True,
            )
            if informative
            else None
        )
        best_q["full_identification_min_library"] = (
            games.summarize_policy(
                _best(full_id, ("library_total_bits", "queries_worst", "queries_expected", "task_active_table_bits_worst")),
                include_tree=True,
            )
            if full_id
            else None
        )
        best_q["partial_identification_min_library"] = (
            games.summarize_policy(
                _best(partial, ("library_total_bits", "queries_worst", "queries_expected", "task_active_table_bits_worst")),
                include_tree=True,
            )
            if partial
            else None
        )
        best_q["partial_identification_min_expected_active"] = (
            games.summarize_policy(
                _best(partial, ("task_active_table_bits_expected", "queries_expected", "library_total_bits")),
                include_tree=True,
            )
            if partial
            else None
        )
        best_q["full_identification_min_expected_active"] = (
            games.summarize_policy(
                _best(full_id, ("task_active_table_bits_expected", "queries_expected", "library_total_bits")),
                include_tree=True,
            )
            if full_id
            else None
        )
        result["query_game"] = {
            "enumeration": enum_info,
            "best_by_objective": best_q,
            "minimax_pareto": [
                games.summarize_policy(p)
                for p in games.pareto_front(qpols, MINIMAX_VECTOR)
            ],
            "expected_pareto": [
                games.summarize_policy(p)
                for p in games.pareto_front(qpols, EXPECTED_VECTOR)
            ],
            "unique_metric_count": len(
                {
                    (
                        p["leaf_count"],
                        p["queries_worst"],
                        str(p["queries_expected"]),
                        p["task_persistent_bits_worst"],
                        str(p["task_persistent_bits_expected"]),
                        p["task_active_table_bits_worst"],
                        p["library_total_bits"],
                    )
                    for p in qpols
                }
            ),
        }
    else:
        result["query_game"] = {"enumeration": {"enumerated": 1, "truncated": False}, "best_by_objective": {}}

    # Sensor game.
    spols = games.enumerate_sensor_policies(family, lc)
    best_s = {}
    for name, fields in SENSOR_OBJECTIVES.items():
        if name == "min_sensor_count_full_id":
            cand = [p for p in spols if p["leaf_count"] == family.m] or spols
            p = _best(cand, fields)
        else:
            p = _best(spols, fields)
        if p is not None:
            best_s[name] = games.summarize_policy(p)
            best_s[name]["objective_fields"] = list(fields)
    nonempty_s = [p for p in spols if p["sensor_count"] > 0]
    best_s["min_library_informative_sensor"] = (
        games.summarize_policy(
            _best(
                nonempty_s,
                (
                    "library_total_bits",
                    "sensor_count",
                    "task_persistent_bits_worst",
                    "task_active_table_bits_worst",
                ),
            )
        )
        if nonempty_s
        else None
    )
    best_s["min_active_informative_sensor"] = (
        games.summarize_policy(
            _best(
                nonempty_s,
                (
                    "task_active_table_bits_worst",
                    "sensor_count",
                    "library_total_bits",
                    "task_persistent_bits_worst",
                ),
            )
        )
        if nonempty_s
        else None
    )
    best_s["min_library_full_identification"] = None
    full_s = [p for p in spols if p["leaf_count"] == family.m]
    if full_s:
        best_s["min_library_full_identification"] = games.summarize_policy(
            _best(full_s, ("library_total_bits", "sensor_count", "sensor_observation_bits_per_run"))
        )
    semua = []
    if family.sensors:
        g_full_mask = games.greedy_min_sensor_full_identification(family)
        if g_full_mask is not None and g_full_mask < (1 << len(family.sensors)):
            p = games.sensor_mask_policy(family, lc, g_full_mask)
            semua.append(("greedy_full_id", p))
        elif g_full_mask == 0:
            semua.append(("greedy_full_id", games.sensor_mask_policy(family, lc, 0)))
        g_lib_mask = games.greedy_library_sensor(family, lc)
        semua.append(("greedy_library", games.sensor_mask_policy(family, lc, g_lib_mask)))
        g_act_mask = games.greedy_active_table_sensor(family, lc)
        semua.append(("greedy_active_table", games.sensor_mask_policy(family, lc, g_act_mask)))
    greedy_summaries = {name: games.summarize_policy(p) for name, p in semua}
    result["sensor_game"] = {
        "mask_count": len(spols),
        "all_masks_brief": [brief(p) for p in spols],
        "best_by_objective": best_s,
        "greedy": greedy_summaries,
        "minimax_pareto": [
            games.summarize_policy(p) for p in games.pareto_front(spols, SENSOR_MINIMAX_VECTOR)
        ],
        "expected_pareto": [
            games.summarize_policy(p) for p in games.pareto_front(spols, SENSOR_EXPECTED_VECTOR)
        ],
    }

    # Explicit greedy-gap facts on sensor count and observation bits.
    sensor_gaps = {}
    if family.sensors:
        g_full_mask = games.greedy_min_sensor_full_identification(family)
        if g_full_mask is not None:
            gpol = games.sensor_mask_policy(family, lc, g_full_mask)
            full_pols = [p for p in spols if p["leaf_count"] == family.m]
            if full_pols:
                exact_min_count = min(p["sensor_count"] for p in full_pols)
                exact_min_obs = min(
                    p["sensor_observation_bits_per_run"]
                    for p in full_pols
                    if p["sensor_count"] == exact_min_count
                )
                sensor_gaps["greedy_full_id"] = {
                    "greedy_mask": gpol["sensor_mask"],
                    "greedy_sensor_count": gpol["sensor_count"],
                    "greedy_observation_bits": gpol["sensor_observation_bits_per_run"],
                    "greedy_library_total_bits": gpol["library_total_bits"],
                    "exact_min_full_id_sensor_count": exact_min_count,
                    "exact_min_observation_bits_given_min_count": exact_min_obs,
                    "count_suboptimal": gpol["sensor_count"] > exact_min_count,
                    "observation_bits_suboptimal": gpol["sensor_observation_bits_per_run"]
                    > exact_min_obs,
                }
        g_lib = greedy_summaries.get("greedy_library")
        if g_lib is not None:
            exact_min_lib = min(p["library_total_bits"] for p in spols)
            sensor_gaps["greedy_library"] = {
                "greedy_mask": g_lib["sensor_mask"],
                "greedy_library_total_bits": g_lib["library_total_bits"],
                "exact_min_library_total_bits": exact_min_lib,
                "library_suboptimal": g_lib["library_total_bits"] > exact_min_lib,
            }
        g_act = greedy_summaries.get("greedy_active_table")
        if g_act is not None:
            exact_min_active = min(p["task_active_table_bits_worst"] for p in spols)
            best_at = _best(
                spols,
                ("task_active_table_bits_worst", "sensor_count", "library_total_bits"),
            )
            sensor_gaps["greedy_active_table"] = {
                "greedy_mask": g_act["sensor_mask"],
                "greedy_active_table_worst": g_act["task_active_table_bits_worst"],
                "greedy_sensor_count": g_act["sensor_count"],
                "exact_min_active_table_worst": exact_min_active,
                "exact_best_active_mask": best_at["sensor_mask"],
                "exact_best_active_sensor_count": best_at["sensor_count"],
                "active_table_suboptimal": g_act["task_active_table_bits_worst"] > exact_min_active,
                "sensor_count_suboptimal_at_tie": (
                    g_act["task_active_table_bits_worst"] == exact_min_active
                    and g_act["sensor_count"] > best_at["sensor_count"]
                ),
            }
    result["sensor_gaps"] = sensor_gaps

    # Belief-adaptive online passive-observation policy (T2).
    if include_belief:
        result["belief_adaptive"] = games.belief_adaptive_policy(family, lc)

    # Aggregate verification counts.
    leaf_records = lc.all_records()
    result["verification"] = {
        "leaf_realizations_built": len(leaf_records),
        "leaf_structure_and_minimality_ok": all(r["verification"]["ok"] for r in leaf_records),
        "leaf_minimality_pairs_checked": sum(
            r["verification"]["minimality_pairs_checked"] for r in leaf_records
        ),
        "leaf_minimality_pairs_distinguished": sum(
            r["verification"]["minimality_pairs_distinguished"] for r in leaf_records
        ),
        "leaf_rollout_checks": sum(r["verification"]["rollout_checks"] for r in leaf_records),
        "leaf_rollout_errors": sum(len(r["verification"]["rollout_errors"]) for r in leaf_records),
    }
    return result
