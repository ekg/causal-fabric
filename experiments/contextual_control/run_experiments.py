"""Reproducible lane-4 contextual observation/control experiments.

Run from the repository root:
    python3 -m experiments.contextual_control.run_experiments \
        --json experiments/contextual_control/results.json
    python3 -m experiments.contextual_control.run_experiments --quick
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .baselines import baseline_summary_for_region, static_tripartite_cut_and_g
from .control import (
    ControlModel,
    actuator_location_table,
    compare_control_environments,
    exact_actuator_location_sets,
    feedback_minimax,
    greedy_feedback_policy,
    open_loop_min,
    open_loop_resource_metrics,
    policy_resource_metrics,
    verify_policy,
)
from .linear_context import (
    construct_minimal_replacement,
    contextual_rank,
    contextual_rank_monotonicity_examples,
    minimal_replacement_rank_bruteforce,
    subspace_from_cells,
)
from .quotient import (
    coupled_quotient_metrics,
    coupled_trace_quotient,
    open_quotient_comparison,
    open_quotient_metrics,
    open_stream_quotient,
)
from .sensing import (
    exact_min_sensors,
    min_individual_observations,
    sensor_greedy_baseline,
    sensor_resource_metrics,
    sensor_trace_table,
)
from .systems import (
    DEFAULT_ENVIRONMENT_NAMES,
    coupled_trajectories,
    make_named_environment,
    trajectories_match_ring,
)


def _endpoint_emit(w: int):
    from .systems import endpoint_pair

    return lambda y: endpoint_pair(y, w)


def build_quotient_experiments() -> dict:
    out: dict = {}

    # Q1: rule 90, w=3, zero initial block, full terminal state observed.
    q1 = {}
    for name, allowed in [
        ("free", (0, 1, 2, 3)),
        ("alphabet03", (0, 3)),
        ("fixed0", (0,)),
    ]:
        q1[name] = open_quotient_comparison(
            90,
            3,
            2,
            allowed,
            initial_states=(0,),
            emit_fn=_endpoint_emit(3),
            final_output_fn=lambda x: x,
            output_bits=2,
        )
    out["rule90_w3_T2_zero_final_state"] = q1

    # Q2: rule 110, w=2, zero initial block, endpoint outputs only.
    q2 = {}
    for name, allowed in [
        ("free", (0, 1, 2, 3)),
        ("fixed0", (0,)),
    ]:
        q2[name] = open_quotient_comparison(
            110,
            2,
            2,
            allowed,
            initial_states=(0,),
            emit_fn=_endpoint_emit(2),
            final_output_fn=None,
            output_bits=2,
        )
    out["rule110_w2_T2_zero_endpoints"] = q2

    # Q3: rule 30, w=2, all initial states, time-dependent pattern vs free.
    q3 = {}
    for name, allowed in [
        ("free", (0, 1, 2, 3)),
        ("pattern03", [(0,), (3,)]),
        ("fixed0", (0,)),
    ]:
        q3[name] = open_quotient_comparison(
            30,
            2,
            2,
            allowed,
            initial_states=tuple(range(4)),
            emit_fn=_endpoint_emit(2),
            final_output_fn=lambda x: x,
            output_bits=2,
        )
    out["rule30_w2_T2_all_pattern"] = q3

    # Sanity limits.
    empty = open_stream_quotient(
        90,
        3,
        2,
        (0, 1, 2, 3),
        initial_states=tuple(range(8)),
        emit_fn=lambda y: (),
        final_output_fn=None,
    )
    full_obs = open_stream_quotient(
        90,
        3,
        2,
        (0, 1, 2, 3),
        initial_states=tuple(range(8)),
        emit_fn=_endpoint_emit(3),
        final_output_fn=None,
        initial_observe_fn=lambda x: x,
    )
    out["sanity_limits"] = {
        "empty_environment_class_counts": empty["class_counts"],
        "empty_environment_metrics": open_quotient_metrics(empty, output_bits=0),
        "full_initial_observation_class_counts": full_obs["class_counts"],
        "full_initial_observation_metrics": open_quotient_metrics(
            full_obs, output_bits=2
        ),
        "empty_gives_zero_bits": open_quotient_metrics(empty, output_bits=0)[
            "persistent_bits"
        ]
        == 0,
        "full_observation_gives_w_bits": open_quotient_metrics(full_obs, output_bits=2)[
            "persistent_bits"
        ]
        == 3,
    }

    # Coupled trace-set quotient example across periodic/feedback environments.
    coupled = {}
    for name in ("free", "fixed0", "swap", "copy", "ring1", "ring1_all"):
        env = make_named_environment(110, 2, name)
        res = coupled_trace_quotient(
            env,
            2,
            initial_states=tuple(range(4)),
            obs_fn=lambda x, q: _endpoint_emit(2)(x),
            terminal_fn=lambda x, q: x,
            include_boundary=False,
        )
        coupled[name] = {
            "class_counts": res["class_counts"],
            "reachable_coupled_counts": res["reachable_coupled_counts"],
            "classes": res["classes"],
            "transitions": res["transitions"],
            "metrics": coupled_quotient_metrics(res, env, output_bits=2),
            "well_formed": res["well_formed"],
        }
    out["coupled_rule110_w2_T2_all_endpoints_terminal_state"] = coupled

    out["ring_embedding_verification"] = [
        trajectories_match_ring(90, 3, 1, 2),
        trajectories_match_ring(30, 2, 2, 2),
        trajectories_match_ring(90, 2, 1, 2, ext_rules=(30,)),
    ]
    return out


def _sensor_witness(
    rule: int,
    w: int,
    horizon: int,
    env_names: tuple[str, ...],
    task: str = "identify",
    target_cell: int | None = None,
    initial_states=None,
    include_trace_tables: bool = True,
) -> dict:
    per_env = {}
    for name in env_names:
        env = make_named_environment(rule, w, name)
        target_fn = (
            (lambda x, q, c=target_cell: (x >> c) & 1)
            if task == "target"
            else None
        )
        trajectories = coupled_trajectories(
            env, horizon, initial_states=initial_states
        )
        exact = exact_min_sensors(
            env,
            horizon,
            task=task,
            target_fn=target_fn,
            initial_states=initial_states,
            trajectories=trajectories,
        )
        greedy = {
            score: sensor_greedy_baseline(
                env,
                horizon,
                task=task,
                target_fn=target_fn,
                initial_states=initial_states,
                score=score,
                trajectories=trajectories,
            )
            for score in ("traces", "pairs", "entropy")
        }
        individual = min_individual_observations(
            env,
            horizon,
            task=task,
            target_fn=target_fn,
            initial_states=initial_states,
            trajectories=trajectories,
        )
        opt_masks = exact["optimal_masks"]
        resource = None
        trace_tables = {}
        if opt_masks:
            mask = opt_masks[0]
            opt_result = {
                **exact,
                "optimal_sets": exact["optimal_sets"],
                "subsets_checked": exact["subsets_checked"],
            }
            resource = sensor_resource_metrics(
                env,
                horizon,
                mask,
                task,
                trajectories,
                opt_result,
                target_fn=target_fn,
                individual_result=individual,
            )
            if include_trace_tables:
                for sm in opt_masks:
                    trace_tables[str(sm)] = sensor_trace_table(
                        env,
                        horizon,
                        sm,
                        task=task,
                        target_fn=target_fn,
                        initial_states=initial_states,
                        trajectories=trajectories,
                    )
        per_env[name] = {
            "exact": exact,
            "greedy": greedy,
            "individual": individual,
            "resource_metrics": resource,
            "trace_tables_for_optimal_masks": trace_tables,
        }
    return {
        "rule": rule,
        "w": w,
        "horizon": horizon,
        "task": task,
        "target_cell": target_cell,
        "per_environment": per_env,
    }


def build_sensor_experiments() -> dict:
    out: dict = {}
    out["rule5_w2_T2_identify_fixed_boundary"] = _sensor_witness(
        5, 2, 2, ("fixed1", "fixed2")
    )
    out["rule6_w3_T2_identify_fixed_vs_parity_feedback"] = _sensor_witness(
        6, 3, 2, ("fixed0", "parity")
    )
    out["rule60_w2_T2_identify_free_greedy_failure"] = _sensor_witness(
        60, 2, 2, ("free",)
    )
    out["rule2_w3_T3_identify_delay_feedback"] = _sensor_witness(
        2, 3, 3, ("delay_swap", "delay_copy"), include_trace_tables=False
    )
    return out


def _control_witness(
    rule: int,
    w: int,
    horizon: int,
    env_names: tuple[str, ...],
    target_cell: int = 0,
    desired: int = 1,
    sensor_mask: int | None = None,
    act_mask: int | None = None,
    include_policies: bool = True,
) -> dict:
    if sensor_mask is None:
        sensor_mask = (1 << w) - 1
    if act_mask is None:
        act_mask = (1 << w) - 1
    per_env = {}
    for name in env_names:
        env = make_named_environment(rule, w, name)
        model = ControlModel(
            env,
            horizon,
            target_cell=target_cell,
            desired=desired,
        )
        fb = feedback_minimax(
            model, sensor_mask, act_mask, build_policy=include_policies
        )
        verify = (
            verify_policy(
                model,
                sensor_mask,
                act_mask,
                fb["policy"],
                fb["min_interventions"],
            )
            if fb["possible"] and include_policies
            else None
        )
        metrics = (
            policy_resource_metrics(
                model,
                sensor_mask,
                act_mask,
                fb["policy"],
                fb,
                verification=verify,
            )
            if fb["possible"] and include_policies
            else None
        )
        ol = open_loop_min(model, act_mask)
        greedy = greedy_feedback_policy(model, sensor_mask, act_mask)
        greedy_verify = (
            verify_policy(
                model,
                sensor_mask,
                act_mask,
                greedy["policy"],
                greedy["min_interventions"],
            )
            if greedy["possible"]
            else None
        )
        rec = {
            "feedback": {
                "possible": fb["possible"],
                "min_interventions": fb["min_interventions"],
                "dp_states_explored": fb["dp_states_explored"],
                "policy": fb.get("policy") if include_policies else None,
                "verification": verify,
                "metrics": metrics,
            },
            "open_loop": {
                "possible": ol["possible"],
                "min_interventions": ol["min_interventions"],
                "example_sequence": ol["example_sequence"],
                "sequences_checked": ol["sequences_checked"],
                "metrics": open_loop_resource_metrics(model, act_mask, ol),
            },
            "greedy_feedback": {
                "possible": greedy["possible"],
                "min_interventions": greedy["min_interventions"],
                "policy": greedy.get("policy") if include_policies else None,
                "verification": greedy_verify,
                "suboptimal": (
                    greedy["possible"] != fb["possible"]
                    or (
                        greedy["possible"]
                        and fb["possible"]
                        and greedy["min_interventions"] != fb["min_interventions"]
                    )
                ),
            },
        }
        per_env[name] = rec
    return {
        "rule": rule,
        "w": w,
        "horizon": horizon,
        "target_cell": target_cell,
        "desired": desired,
        "sensor_mask": sensor_mask,
        "actuator_mask": act_mask,
        "per_environment": per_env,
    }


def build_control_experiments() -> dict:
    out: dict = {}
    out["rule2_w2_T2_full_sensors"] = _control_witness(
        2, 2, 2, ("fixed0", "free"), include_policies=True
    )
    out["rule2_w2_T2_sensor_cell0"] = _control_witness(
        2, 2, 2, ("fixed0", "free"), sensor_mask=1, include_policies=False
    )
    out["rule14_w2_T2_feedback_value_across_env"] = _control_witness(
        14,
        2,
        2,
        ("fixed0", "swap", "ring1", "free"),
        include_policies=True,
    )
    out["rule60_linear_w2_T2"] = _control_witness(
        60, 2, 2, ("fixed0", "swap", "free"), include_policies=True
    )
    out["rule2_w3_T2_heldout_size"] = _control_witness(
        2, 3, 2, ("fixed0", "free"), include_policies=True
    )
    return out


def build_actuator_experiments() -> dict:
    out: dict = {}
    # Open-loop actuator placement: rule 14, w=2, T=2.
    open_tables = {}
    for name in ("fixed0", "fixed3"):
        env = make_named_environment(14, 2, name)
        model = ControlModel(env, 2, target_cell=0, desired=1)
        table = actuator_location_table(model, "open")
        opt_locs = table["optimal_locations"]
        details = {}
        for loc in opt_locs:
            am = 1 << loc
            res = open_loop_min(model, am)
            details[str(loc)] = {
                "result": res,
                "metrics": open_loop_resource_metrics(model, am, res),
            }
        open_tables[name] = {
            "table": table,
            "optimal_location_details": details,
            "exact_location_sets": exact_actuator_location_sets(model, "open"),
        }
    out["rule14_w2_T2_open_loop_location"] = open_tables

    # Feedback actuator placement with restricted sensor cell 0.
    fb_tables = {}
    for name in ("fixed2", "ring1"):
        env = make_named_environment(94, 2, name)
        model = ControlModel(env, 2, target_cell=0, desired=1)
        table = actuator_location_table(model, "feedback", sensor_mask=1)
        opt_locs = table["optimal_locations"]
        details = {}
        for loc in opt_locs:
            am = 1 << loc
            res = feedback_minimax(model, 1, am, build_policy=True)
            ver = (
                verify_policy(model, 1, am, res["policy"], res["min_interventions"])
                if res["possible"]
                else None
            )
            metrics = (
                policy_resource_metrics(model, 1, am, res["policy"], res, ver)
                if res["possible"]
                else None
            )
            details[str(loc)] = {
                "result": res,
                "verification": ver,
                "metrics": metrics,
            }
        fb_tables[name] = {
            "table": table,
            "optimal_location_details": details,
            "exact_location_sets": exact_actuator_location_sets(
                model, "feedback", sensor_mask=1
            ),
        }
    out["rule94_w2_T2_feedback_sensor_cell0_location"] = fb_tables
    return out


def build_linear_experiments() -> dict:
    from experiments.observability.linear import ca_matrix

    rules = (170, 240)
    n = 3
    U = subspace_from_cells([0, 1], n)
    environments = {
        "E0_observe_cells_0_2": {
            "U_basis": U,
            "W_basis": subspace_from_cells([0, 2], n),
        },
        "E1_observe_cells_1_2": {
            "U_basis": U,
            "W_basis": subspace_from_cells([1, 2], n),
        },
    }
    maps = {str(r): ca_matrix(r, n) for r in rules}
    ranks = {}
    replacements = {}
    brute = {}
    for r in rules:
        T = maps[str(r)]
        for ename, ed in environments.items():
            key = f"rule{r}_{ename}"
            ranks[key] = contextual_rank(T, ed["U_basis"], ed["W_basis"])
            replacements[key] = construct_minimal_replacement(
                T, ed["U_basis"], ed["W_basis"]
            )
            brute[key] = minimal_replacement_rank_bruteforce(
                T, ed["U_basis"], ed["W_basis"]
            )
    # Explicit restricted output maps for the witness.
    restricted_maps = {}
    for r in rules:
        T = maps[str(r)]
        restricted_maps[str(r)] = {
            "T_rows": T,
            "on_U_basis": {},
        }
        for ename, ed in environments.items():
            rows = []
            for u in ed["U_basis"]:
                y = 0
                for i, row in enumerate(T):
                    if ((row & u).bit_count() & 1):
                        y |= 1 << i
                rows.append(y)
            restricted_maps[str(r)]["on_U_basis"][ename] = rows

    return {
        "reversal_witness": {
            "regions": {"rule170": maps["170"], "rule240": maps["240"]},
            "n": n,
            "U_basis_same_in_both_envs": U,
            "environments": environments,
            "contextual_ranks": ranks,
            "constructed_minimal_replacements": replacements,
            "bruteforce_minimal_ranks": brute,
            "bruteforce_matches_formula": all(
                brute[k] == ranks[k] for k in ranks
            ),
            "restricted_output_maps": restricted_maps,
            "ordering_reversal": {
                "E0_rule170_vs_rule240": [
                    ranks["rule170_E0_observe_cells_0_2"],
                    ranks["rule240_E0_observe_cells_0_2"],
                ],
                "E1_rule170_vs_rule240": [
                    ranks["rule170_E1_observe_cells_1_2"],
                    ranks["rule240_E1_observe_cells_1_2"],
                ],
                "reverses": (
                    (
                        ranks["rule170_E0_observe_cells_0_2"]
                        - ranks["rule240_E0_observe_cells_0_2"]
                    )
                    * (
                        ranks["rule170_E1_observe_cells_1_2"]
                        - ranks["rule240_E1_observe_cells_1_2"]
                    )
                    < 0
                ),
            },
        },
        "monotonicity_checks": contextual_rank_monotonicity_examples(),
    }



def build_ca_reversal_experiment() -> dict:
    """Nonlinear CA-rule pair with identical cut profiles reversing under E.

    Rules 1 and 127 on n=3 have identical exact one-step party cut profiles
    (flattening rank 3 on each single-cell party cut, non-flat), are both
    nonlinear and non-bijective, and have equal ring image size 2.  With
    w=3, T=2, all initial states and endpoint-only outputs, their contextual
    persistent-bit costs reverse between fixed boundary 0 and fixed boundary 3.
    """
    from experiments.observability.linear import rule_bit

    rules = (1, 127)
    profiles = {str(r): static_tripartite_cut_and_g(r, 3) for r in rules}
    cut_equal = all(
        profiles["1"]["party_profiles"][i]["flattening_rank"]
        == profiles["127"]["party_profiles"][i]["flattening_rank"]
        and profiles["1"]["party_profiles"][i]["flat_certified"]
        == profiles["127"]["party_profiles"][i]["flat_certified"]
        and profiles["1"]["party_profiles"][i]["normalized_squared_singular_value"]
        == profiles["127"]["party_profiles"][i]["normalized_squared_singular_value"]
        for i in range(3)
    )

    conventional = {}
    for r in rules:
        ring_image = set()
        for x in range(8):
            y = 0
            for i in range(3):
                left = (x >> ((i - 1) % 3)) & 1
                center = (x >> i) & 1
                right = (x >> ((i + 1) % 3)) & 1
                y |= rule_bit(r, left, center, right) << i
            ring_image.add(y)
        from experiments.observability.linear import linear_coefficients

        conventional[str(r)] = {
            "linear_or_affine_in_ca_convention": linear_coefficients(r) is not None,
            "ring_one_step_image_size": len(ring_image),
            "ring_bijective": len(ring_image) == 8,
        }

    per_env = {}
    for name, allowed in [("fixed0", (0,)), ("fixed3", (3,))]:
        per_env[name] = {}
        for r in rules:
            comp = open_quotient_comparison(
                r,
                3,
                2,
                allowed,
                initial_states=tuple(range(8)),
                emit_fn=_endpoint_emit(3),
                final_output_fn=None,
                output_bits=2,
            )
            per_env[name][str(r)] = {
                "class_counts": comp["contextual"]["class_counts"],
                "persistent_bits": comp["contextual"]["metrics"]["persistent_bits"],
                "classes": comp["contextual"]["classes"],
                "transitions": comp["contextual"]["transitions"],
                "metrics": comp["contextual"]["metrics"],
                "verification": comp["contextual"]["verification"],
                "uncontextual_free_class_counts": comp["uncontextual_free"]["class_counts"],
                "uncontextual_free_persistent_bits": comp["uncontextual_free"]["metrics"]["persistent_bits"],
            }

    free_uncontextual = {}
    for r in rules:
        comp = open_quotient_comparison(
            r,
            3,
            2,
            (0, 1, 2, 3),
            initial_states=tuple(range(8)),
            emit_fn=_endpoint_emit(3),
            final_output_fn=None,
            output_bits=2,
        )
        free_uncontextual[str(r)] = {
            "class_counts": comp["uncontextual_free"]["class_counts"],
            "persistent_bits": comp["uncontextual_free"]["metrics"]["persistent_bits"],
        }

    bits_fixed0 = [
        per_env["fixed0"]["1"]["persistent_bits"],
        per_env["fixed0"]["127"]["persistent_bits"],
    ]
    bits_fixed3 = [
        per_env["fixed3"]["1"]["persistent_bits"],
        per_env["fixed3"]["127"]["persistent_bits"],
    ]
    return {
        "rules": list(rules),
        "w": 3,
        "horizon": 2,
        "task": "all initial states, endpoint outputs only (lane-6 benchmark convention)",
        "static_cut_profiles": profiles,
        "static_cut_profiles_identical": cut_equal,
        "conventional_dynamics": conventional,
        "uncontextual_free_quotient": free_uncontextual,
        "per_environment": per_env,
        "ordering_reversal": {
            "E_fixed0_rule1_vs_rule127_bits": bits_fixed0,
            "E_fixed3_rule1_vs_rule127_bits": bits_fixed3,
            "reverses": (bits_fixed0[0] - bits_fixed0[1])
            * (bits_fixed3[0] - bits_fixed3[1])
            < 0,
        },
    }

def _summarize_sensor_scan(
    rules: list[int],
    w: int,
    horizon: int,
    env_names: tuple[str, ...],
    greedy_scores: tuple[str, ...] = ("traces", "pairs", "entropy"),
) -> dict:
    per_rule = {}
    diff_rules = []
    unique_diff_pairs = []
    greedy_failures = []
    for rule in rules:
        per_env = {}
        for name in env_names:
            env = make_named_environment(rule, w, name)
            trajectories = coupled_trajectories(env, horizon)
            exact = exact_min_sensors(
                env, horizon, task="identify", trajectories=trajectories
            )
            greedy = {}
            for score in greedy_scores:
                gr = sensor_greedy_baseline(
                    env,
                    horizon,
                    task="identify",
                    score=score,
                    trajectories=trajectories,
                )
                greedy[score] = {
                    "cost": gr["cost"],
                    "selected_cells": gr["selected_cells"],
                    "valid": gr["valid"],
                }
                if exact["possible"] and (
                    not gr["valid"] or gr["cost"] > exact["min_sensor_count"]
                ):
                    greedy_failures.append(
                        {
                            "rule": rule,
                            "environment": name,
                            "score": score,
                            "exact_min": exact["min_sensor_count"],
                            "greedy_cost": gr["cost"],
                            "greedy_valid": gr["valid"],
                        }
                    )
            per_env[name] = {
                "min_sensor_count": exact["min_sensor_count"],
                "optimal_sets": exact["optimal_sets"],
                "greedy": greedy,
            }
        # Detect optimal-set differences and unique same-cost differences.
        names = list(env_names)
        sets_differ = False
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = names[i], names[j]
                ra, rb = per_env[a], per_env[b]
                if ra["optimal_sets"] != rb["optimal_sets"]:
                    sets_differ = True
                if (
                    len(ra["optimal_sets"]) == 1
                    and len(rb["optimal_sets"]) == 1
                    and ra["optimal_sets"] != rb["optimal_sets"]
                    and ra["min_sensor_count"] == rb["min_sensor_count"]
                ):
                    unique_diff_pairs.append(
                        {
                            "rule": rule,
                            "env_a": a,
                            "env_b": b,
                            "cost": ra["min_sensor_count"],
                            "sets_a": ra["optimal_sets"],
                            "sets_b": rb["optimal_sets"],
                        }
                    )
        if sets_differ:
            diff_rules.append(rule)
    return {
        "rules_scanned": len(rules),
        "w": w,
        "horizon": horizon,
        "environments": list(env_names),
        "rules_with_environment_dependent_optimal_sets": diff_rules,
        "num_rules_with_environment_dependent_optimal_sets": len(diff_rules),
        "unique_same_cost_different_optimal_sets_count": len(unique_diff_pairs),
        "unique_same_cost_different_optimal_sets_examples": unique_diff_pairs[:12],
        "greedy_failures_count": len(greedy_failures),
        "greedy_failures_examples": greedy_failures[:12],
        "greedy_failure_rules": sorted({g["rule"] for g in greedy_failures}),
    }


def _summarize_control_scan(
    rules: list[int],
    w: int,
    horizon: int,
    env_names: tuple[str, ...],
    evaluate_greedy: bool = False,
) -> dict:
    per_rule = {}
    feedback_changes = []
    open_loop_changes = []
    gap_changes = []
    greedy_failures = []
    for rule in rules:
        per_env = {}
        for name in env_names:
            env = make_named_environment(rule, w, name)
            model = ControlModel(env, horizon, target_cell=0, desired=1)
            fb = feedback_minimax(model, (1 << w) - 1, (1 << w) - 1)
            ol = open_loop_min(model, (1 << w) - 1)
            rec = {
                "feedback": fb["min_interventions"],
                "open_loop": ol["min_interventions"],
                "feedback_possible": fb["possible"],
                "open_loop_possible": ol["possible"],
            }
            if evaluate_greedy:
                gr = greedy_feedback_policy(model, (1 << w) - 1, (1 << w) - 1)
                rec["greedy_feedback"] = gr["min_interventions"]
                rec["greedy_possible"] = gr["possible"]
                if (
                    gr["possible"] != fb["possible"]
                    or (
                        gr["possible"]
                        and fb["possible"]
                        and gr["min_interventions"] != fb["min_interventions"]
                    )
                ):
                    greedy_failures.append(
                        {
                            "rule": rule,
                            "environment": name,
                            "exact_feedback": fb["min_interventions"],
                            "greedy_feedback": gr["min_interventions"],
                            "greedy_possible": gr["possible"],
                        }
                    )
            per_env[name] = rec
        names = list(env_names)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = names[i], names[j]
                ra, rb = per_env[a], per_env[b]
                if ra["feedback"] != rb["feedback"]:
                    feedback_changes.append(
                        {
                            "rule": rule,
                            "env_a": a,
                            "env_b": b,
                            "a": ra["feedback"],
                            "b": rb["feedback"],
                        }
                    )
                if ra["open_loop"] != rb["open_loop"]:
                    open_loop_changes.append(
                        {
                            "rule": rule,
                            "env_a": a,
                            "env_b": b,
                            "a": ra["open_loop"],
                            "b": rb["open_loop"],
                        }
                    )
                ga = (
                    None
                    if ra["open_loop"] is None or ra["feedback"] is None
                    else ra["open_loop"] - ra["feedback"]
                )
                gb = (
                    None
                    if rb["open_loop"] is None or rb["feedback"] is None
                    else rb["open_loop"] - rb["feedback"]
                )
                if ga != gb:
                    gap_changes.append(
                        {
                            "rule": rule,
                            "env_a": a,
                            "env_b": b,
                            "gap_a": ga,
                            "gap_b": gb,
                        }
                    )
    return {
        "rules_scanned": len(rules),
        "w": w,
        "horizon": horizon,
        "environments": list(env_names),
        "num_feedback_cost_changes": len(feedback_changes),
        "feedback_cost_changes_examples": feedback_changes[:12],
        "feedback_cost_change_rules": sorted({c["rule"] for c in feedback_changes}),
        "num_open_loop_cost_changes": len(open_loop_changes),
        "open_loop_cost_changes_examples": open_loop_changes[:12],
        "num_feedback_gap_changes": len(gap_changes),
        "feedback_gap_changes_examples": gap_changes[:12],
        "num_greedy_failures": len(greedy_failures),
        "greedy_failure_examples": greedy_failures[:12],
        "greedy_failure_rules": sorted({g["rule"] for g in greedy_failures}),
    }


def build_scans(quick: bool = False) -> dict:
    discovery_even = list(range(0, 256, 2))
    heldout_odd = list(range(1, 256, 2))
    sensor_envs = (
        "fixed0",
        "fixed1",
        "fixed2",
        "fixed3",
        "swap",
        "copy",
        "parity",
        "ring1",
        "ring2",
    )
    sensor_envs_with_free = sensor_envs + ("free",)
    control_envs = (
        "fixed0",
        "fixed3",
        "swap",
        "parity",
        "ring1",
        "ring2",
        "free",
    )

    # Quotient environment dependence scan (fast, exact).
    def quotient_summary(rules, w, horizon):
        diff_rules = []
        per_rule = {}
        for rule in rules:
            vals = {}
            for name, allowed in [
                ("free", (0, 1, 2, 3)),
                ("fixed0", (0,)),
                ("fixed3", (3,)),
                ("alphabet03", (0, 3)),
            ]:
                q = open_stream_quotient(
                    rule,
                    w,
                    horizon,
                    allowed,
                    initial_states=tuple(range(1 << w)),
                    emit_fn=_endpoint_emit(w),
                    final_output_fn=None,
                )
                vals[name] = {
                    "max_classes": max(q["class_counts"]),
                    "class_counts": q["class_counts"],
                }
            if len({v["max_classes"] for v in vals.values()}) > 1:
                diff_rules.append(rule)
                per_rule[str(rule)] = {
                    k: v["max_classes"] for k, v in vals.items()
                }
        return {
            "rules_scanned": len(rules),
            "w": w,
            "horizon": horizon,
            "rules_with_environment_dependent_persistence": diff_rules,
            "num_rules_with_environment_dependent_persistence": len(diff_rules),
            "max_classes_by_env_for_differing_rules": per_rule,
        }

    scans: dict = {
        "declared_split": {
            "discovery": "even elementary CA rules 0,2,...,254 at w=2,T=2",
            "heldout_rules": "odd elementary CA rules 1,3,...,255 at w=2,T=2",
            "heldout_size": "odd elementary CA rules at w=3,T=2 (and selected w=3,T=3 sensor witness rule 2)",
            "no_asymptotic_claim": "finite exact scans; no exponent or universal rate is inferred",
        },
        "quotient": {
            "discovery_w2_T2": quotient_summary(discovery_even, 2, 2),
        },
        "sensor": {
            "discovery_w2_T2": _summarize_sensor_scan(
                discovery_even, 2, 2, sensor_envs_with_free
            ),
        },
        "control": {
            "discovery_w2_T2": _summarize_control_scan(
                discovery_even, 2, 2, control_envs, evaluate_greedy=True
            ),
        },
    }
    if not quick:
        scans["quotient"]["heldout_odd_w2_T2"] = quotient_summary(
            heldout_odd, 2, 2
        )
        scans["quotient"]["heldout_odd_w3_T2"] = quotient_summary(
            heldout_odd, 3, 2
        )
        scans["sensor"]["heldout_odd_w2_T2"] = _summarize_sensor_scan(
            heldout_odd, 2, 2, sensor_envs_with_free
        )
        scans["sensor"]["heldout_odd_w3_T2"] = _summarize_sensor_scan(
            heldout_odd, 3, 2, sensor_envs
        )
        scans["control"]["heldout_odd_w2_T2"] = _summarize_control_scan(
            heldout_odd, 2, 2, control_envs, evaluate_greedy=True
        )
        scans["control"]["heldout_odd_w3_T2"] = _summarize_control_scan(
            heldout_odd,
            3,
            2,
            ("fixed0", "fixed3", "swap", "parity", "ring1", "free"),
            evaluate_greedy=False,
        )
    return scans


def build_resource_accounting(results: dict) -> dict:
    """Concise extraction of separated cost vs table/preprocessing/runtime."""
    q = results["quotient_experiments"]["rule90_w3_T2_zero_final_state"]
    c = results["control_experiments"]["rule2_w2_T2_full_sensors"]
    s = results["sensor_experiments"][
        "rule6_w3_T2_identify_fixed_vs_parity_feedback"
    ]
    return {
        "quotient_rule90_w3_T2_zero_final_state": {
            env: {
                "persistent_bits": q[env]["contextual"]["metrics"]["persistent_bits"],
                "quotient_transition_bits": q[env]["contextual"]["metrics"][
                    "quotient_transition_bits"
                ],
                "full_state_bits": q[env]["full_state_baseline"]["persistent_bits"],
                "interface_table_bits": q[env]["contextual"]["metrics"][
                    "interface_and_preprocessing"
                ]["interface_table_bits"],
                "preprocessing_states": q[env]["contextual"]["metrics"][
                    "interface_and_preprocessing"
                ]["preprocessing_states_evaluated"],
                "runtime_lookups_per_step": q[env]["contextual"]["metrics"][
                    "runtime"
                ]["quotient_table_lookups_per_step"],
            }
            for env in ("free", "alphabet03", "fixed0")
        },
        "control_rule2_w2_T2_full_sensors": {
            env: {
                "min_interventions_feedback": c["per_environment"][env]["feedback"][
                    "min_interventions"
                ],
                "min_interventions_open_loop": c["per_environment"][env][
                    "open_loop"
                ]["min_interventions"],
                "policy_table_bits": (
                    None
                    if c["per_environment"][env]["feedback"]["metrics"] is None
                    else c["per_environment"][env]["feedback"]["metrics"][
                        "policy_table_bits"
                    ]
                ),
                "environment_interface_bits": (
                    None
                    if c["per_environment"][env]["feedback"]["metrics"] is None
                    else c["per_environment"][env]["feedback"]["metrics"][
                        "interface_and_preprocessing"
                    ]["env_interface_table_bits"]
                ),
                "dp_states_explored": c["per_environment"][env]["feedback"][
                    "dp_states_explored"
                ],
                "runtime_policy_lookups_per_step": (
                    None
                    if c["per_environment"][env]["feedback"]["metrics"] is None
                    else c["per_environment"][env]["feedback"]["metrics"][
                        "runtime"
                    ]["policy_table_lookups_per_step"]
                ),
            }
            for env in ("fixed0", "free")
        },
        "sensor_rule6_w3_T2": {
            env: {
                "grouped_sensor_count": s["per_environment"][env]["exact"][
                    "min_sensor_count"
                ],
                "individual_observation_min": s["per_environment"][env][
                    "individual"
                ]["min_individual_observations"],
                "trace_decision_table_bits": s["per_environment"][env][
                    "resource_metrics"
                ]["interface_and_preprocessing"]["trace_decision_table_bits"],
                "interface_table_bits": s["per_environment"][env][
                    "resource_metrics"
                ]["interface_and_preprocessing"]["env_interface_table_bits"],
                "preprocessing_subsets_checked": s["per_environment"][env][
                    "exact"
                ]["subsets_checked"],
                "runtime_sensor_bits_per_step": s["per_environment"][env][
                    "resource_metrics"
                ]["runtime"]["sensor_bits_read_per_step"],
            }
            for env in ("fixed0", "parity")
        },
    }


def build_baseline_comparisons() -> dict:
    regions = {}
    for rule, w, horizon in [
        (90, 3, 2),
        (110, 2, 2),
        (30, 2, 2),
        (5, 2, 2),
        (6, 3, 2),
        (60, 2, 2),
        (2, 2, 2),
        (14, 2, 2),
        (94, 2, 2),
        (170, 3, 1),
        (240, 3, 1),
    ]:
        key = f"rule{rule}_w{w}_T{horizon}"
        regions[key] = baseline_summary_for_region(rule, w, horizon)
    return regions


def run_all(quick: bool = False) -> dict:
    results = {
        "lane": "round3-lane4-contextual-observation-control",
        "status_labels": (
            "exact finite enumeration/DP over GF(2) and integers; "
            "proved claims are algebraic/definitional, finite scans are proved for the stated finite scope"
        ),
        "declared_models": {
            "region": "open w-cell block of an elementary radius-one CA rule",
            "environment": (
                "finite-state nondeterministic boundary generator with explicit "
                "(b, q_next) transitions; includes free, fixed, restricted alphabet, "
                "periodic ring embedding, stateless and delayed endpoint feedback"
            ),
            "observation": "projection of x_t onto declared sensor cells; boundary symbols unobserved unless determined by history",
            "intervention": "additive XOR mask u_t after update; cost popcount(u_t)",
            "cost_units": {
                "memory": "ceil(log2(max layer residual class count)) persistent bits",
                "sensing": "grouped sensor locations (whole trace charged once); individual (cell,time) bits are separate baseline",
                "control": "worst-case sum of popcount(u_t) along a path",
                "tables": "interface/preprocessing tables reported separately from cost and runtime",
            },
        },
        "quotient_experiments": build_quotient_experiments(),
        "sensor_experiments": build_sensor_experiments(),
        "control_experiments": build_control_experiments(),
        "actuator_experiments": build_actuator_experiments(),
        "linear_experiments": build_linear_experiments(),
        "ca_reversal_experiment": build_ca_reversal_experiment(),
        "baseline_comparisons": build_baseline_comparisons(),
    }
    results["resource_accounting"] = build_resource_accounting(results)
    results["scans"] = build_scans(quick=quick)
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--json",
        type=str,
        default="experiments/contextual_control/results.json",
        help="output JSON path",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="run witnesses plus discovery scans only (skip held-out scans)",
    )
    args = parser.parse_args()
    results = run_all(quick=args.quick)
    path = Path(args.json)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(results, sort_keys=True, indent=1) + "\n")
    print(f"wrote {path} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
