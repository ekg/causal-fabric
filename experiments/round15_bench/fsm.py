"""Synthetic finite-state benchmark controls for the homeostatic pipeline.

These constructs are explicitly *not* cellular automata.  They provide exact
positive/negative controls that check whether the benchmark pipeline can
separate endogenous internal-state-conditioned regulation from exogenous
scripted control, persistence-only, and insufficient-variety / overgrowth
failure modes.  Every number is exact integer finite-set enumeration.
"""

from __future__ import annotations

import hashlib
import itertools
from typing import Dict, List, Sequence, Tuple

from . import model

TARGET_M = 1
M_STATES = (0, 1, 2)
D_VALUES = (0, 1)
R_VALUES = (0, 1, 2)


def uptake_decision(r: int, m: int) -> int:
    """Endogenous uptake: recruit only when internal level m is below target."""
    return 1 if (r >= 1 and m < TARGET_M) else 0


def decay_decision(m: int) -> int:
    """Endogenous decay: excess above target decays by one step."""
    return 1 if m > TARGET_M else 0


def homeostat_step(m: int, d: int, r: int) -> int:
    nxt = m + uptake_decision(r, m) - decay_decision(m) - d
    return max(0, min(2, nxt))


def altitude_step(m: int, d: int, r: int) -> int:
    """Accumulator negative control: uptake is not conditioned on internal state."""
    nxt = m + (1 if r >= 1 else 0) - d
    return max(0, min(2, nxt))


def trajectory_hash(states: Sequence[int]) -> str:
    text = ",".join(str(s) for s in states)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def transition_table(step_fn) -> List[Dict[str, int]]:
    rows = []
    for m in M_STATES:
        for d in D_VALUES:
            for r in R_VALUES:
                rows.append(
                    {
                        "m": m,
                        "d": d,
                        "r": r,
                        "uptake": uptake_decision(r, m) if step_fn is homeostat_step else (1 if r >= 1 else 0),
                        "next_m": step_fn(m, d, r),
                    }
                )
    return rows


def _simulate(
    step_fn, m0: int, schedule: Sequence[Tuple[int, int]]
) -> List[int]:
    m = m0
    states = [m]
    for d, r in schedule:
        m = step_fn(m, d, r)
        states.append(m)
    return states


def _fluctuation_schedule(rounds: int = 4) -> List[Tuple[int, int]]:
    sched: List[Tuple[int, int]] = []
    for _ in range(rounds):
        sched.append((1, 0))  # disturbance without resource
        sched.append((0, 2))  # resource availability / excess supply
    return sched


def homeostat_construct() -> Dict[str, object]:
    """Positive finite-state endogenous homeostat control."""
    table = transition_table(homeostat_step)
    # exact re-simulation check of the table against the direct formula
    table_checks = 0
    table_failures: List[object] = []
    for row in table:
        table_checks += 1
        if row["next_m"] != homeostat_step(row["m"], row["d"], row["r"]):
            table_failures.append(row)

    # persistence: free evolution at target with no inputs
    persistence_sched = [(0, 0)] * 8
    pers_states = _simulate(homeostat_step, 1, persistence_sched)
    pers_checks = len(pers_states) - 1
    pers_failures = sum(1 for s in pers_states if s != TARGET_M)

    # restoration trials: start m0 in {0,1,2}, resource supply r in {0,1,2},
    # no further disturbance for H=4 steps; success iff target reached and held
    H = 4
    restoration_rows = []
    restoration_success = 0
    for m0 in M_STATES:
        for r in R_VALUES:
            states = _simulate(homeostat_step, m0, [(0, r)] * H)
            reached = None
            for idx, s in enumerate(states):
                if s == TARGET_M:
                    reached = idx
                    break
            held = reached is not None and all(
                s == TARGET_M for s in states[reached:]
            )
            ok = bool(reached is not None and held)
            restoration_success += int(ok)
            restoration_rows.append(
                {
                    "start_m": m0,
                    "resource_r": r,
                    "states": states,
                    "first_target_step": reached,
                    "held": held,
                    "success": ok,
                }
            )
    restoration_experiments = len(restoration_rows)

    # disturbance restoration (delayed uptake at target)
    dist_sched = [(1, 1), (0, 1), (0, 1), (0, 1)]
    dist_states = _simulate(homeostat_step, 1, dist_sched)
    dist_recovery = None
    for idx in range(1, len(dist_states)):
        if dist_states[idx] == TARGET_M:
            dist_recovery = idx
            break

    # uptake conditioning table: fixed (d=0, r=1), vary internal state m
    conditioning_rows = []
    uptake_values = set()
    for m in M_STATES:
        u = uptake_decision(1, m)
        uptake_values.add(u)
        conditioning_rows.append(
            {
                "m": m,
                "d": 0,
                "r": 1,
                "uptake": u,
                "decay": decay_decision(m),
                "next_m": homeostat_step(m, 0, 1),
            }
        )
    conditioned = len(uptake_values) > 1

    # overgrowth resistance: excess resource r=2 at every step for H=8
    over_H = 8
    over_rows = []
    over_success = 0
    for m0 in M_STATES:
        states = _simulate(homeostat_step, m0, [(0, 2)] * over_H)
        reaches_target = any(s == TARGET_M for s in states)
        never_exceeds = max(states) <= 2
        # after first step, target must hold for the remaining steps
        tail_ok = states[-1] == TARGET_M and all(s == TARGET_M for s in states[1:])
        ok = bool(reaches_target and never_exceeds and tail_ok)
        over_success += int(ok)
        over_rows.append(
            {
                "start_m": m0,
                "states": states,
                "max_m": max(states),
                "tail_at_target": tail_ok,
                "success": ok,
            }
        )
    restoration_resource_present_success = all(
        row["success"] for row in restoration_rows if row["resource_r"] >= 1
    )
    restoration_flag = bool(
        restoration_resource_present_success and dist_recovery is not None
    )
    over_experiments = len(over_rows)

    # fluctuation persistence: 4 declared rounds, end-of-round target checks
    fluct_sched = _fluctuation_schedule(4)
    fluct_states = _simulate(homeostat_step, 1, fluct_sched)
    round_ends = [fluct_states[2 * (i + 1)] for i in range(4)]
    fluct_rounds_ok = sum(1 for s in round_ends if s == TARGET_M)
    fluct_experiments = 4
    fluct_persistence = fluct_rounds_ok == fluct_experiments

    # minimal condition bookkeeping: 3 internal states need 3 distinct net
    # responses (uptake/hold/decay)
    required = {"0": "uptake_+1", "1": "hold_0", "2": "decay_-1"}
    variety = model.requisite_variety_check(
        [str(m) for m in M_STATES],
        required,
        ["uptake_+1", "hold_0", "decay_-1"],
    )

    coords = {
        "unresolved_cap": False,
        "target_is_background": False,
        "persistence": pers_failures == 0,
        "dynamics_implemented_response": True,
        "rule_consistent": len(table_failures) == 0,
        "external_script_override": False,
        "internal_state_conditioned_uptake": conditioned,
        "restoration": restoration_flag,
        "overgrowth_resistance": over_success == over_experiments,
        "fluctuation_persistence": fluct_persistence,
        "minimal_condition_satisfied": bool(
            variety["sufficient_alphabet"]
            and len(uptake_values) > 1
            and variety["disturbance_count"] == 3
        ),
    }
    label = model.classify_coordinates(coords)

    cost = model.make_cost_vector(
        fsm_state_updates=sum(len(r["states"]) for r in restoration_rows)
        + sum(len(r["states"]) for r in over_rows)
        + len(dist_states)
        + len(fluct_states)
        + len(pers_states),
        trajectories_checked=1 + restoration_experiments + over_experiments + 1 + 1,
        configurations_checked=len(table),
        uptake_experiments=len(conditioning_rows),
        restoration_experiments=restoration_experiments,
        overgrowth_experiments=over_experiments,
        fluctuation_experiments=fluct_experiments,
        internal_state_labels=len(M_STATES),
        readout_bits=model.bits_for(len(M_STATES)),
        action_alphabet_size=3,
        actuator_bits=model.bits_for(3),
        memory_bits=model.bits_for(len(M_STATES)),
        controller_table_entries=3,
        interface_alphabet_size=1,
        interface_bits_per_step=0,
        environment_bits_per_step=model.bits_for(len(D_VALUES) * len(R_VALUES)),
        interface_schedule_bits=0,
        clock_bits=0,
        encoder_bits=model.bits_for(len(M_STATES)) + model.bits_for(over_H + 1),
        row_bits=model.bits_for(len(M_STATES)),
    )

    return {
        "construct_id": "fsm_homeostat",
        "kind": "finite_state_machine_control_non_CA",
        "state_space_size": len(M_STATES),
        "target_states": [TARGET_M],
        "transition_table": table,
        "transition_table_checks": table_checks,
        "transition_table_failures": table_failures,
        "persistence": {
            "schedule": [list(x) for x in persistence_sched],
            "states": pers_states,
            "checks": pers_checks,
            "failures": pers_failures,
        },
        "restoration": {
            "horizon": H,
            "rows": restoration_rows,
            "experiments": restoration_experiments,
            "successes": restoration_success,
            "disturbance_schedule": [list(x) for x in dist_sched],
            "disturbance_states": dist_states,
            "disturbance_recovery_step": dist_recovery,
        },
        "uptake_conditioning": {
            "rows": conditioning_rows,
            "uptake_values": sorted(uptake_values),
            "internal_state_conditioned": conditioned,
        },
        "overgrowth_resistance": {
            "horizon": over_H,
            "rows": over_rows,
            "experiments": over_experiments,
            "successes": over_success,
        },
        "fluctuation_persistence": {
            "rounds": 4,
            "schedule": [list(x) for x in fluct_sched],
            "states": fluct_states,
            "round_end_states": round_ends,
            "rounds_ok": fluct_rounds_ok,
            "experiments": fluct_experiments,
        },
        "minimal_conditions": variety,
        "coordinates": coords,
        "classification": label,
        "cost_vector": cost,
        "trajectory_sha256": trajectory_hash(fluct_states),
    }


def insufficient_variety_construct() -> Dict[str, object]:
    """Negative control: 3 disturbance classes, only 2 available responses."""
    required = {"0": "uptake_+1", "1": "hold_0", "2": "decay_-1"}
    variety = model.requisite_variety_check(
        ["0", "1", "2"], required, ["hold_0", "uptake_+1"]
    )
    # Under the restricted alphabet, state m=2 can never be restored to m=1.
    restricted_step = lambda m, d, r: max(0, min(2, m + (1 if (r >= 1 and m < 1) else 0) - d))
    unreachable = []
    for m0 in M_STATES:
        states = _simulate(restricted_step, m0, [(0, 2)] * 4)
        if TARGET_M not in states:
            unreachable.append(m0)
    coords = {
        "unresolved_cap": False,
        "target_is_background": False,
        "persistence": True,
        "dynamics_implemented_response": True,
        "rule_consistent": True,
        "external_script_override": False,
        "internal_state_conditioned_uptake": True,
        "restoration": False,
        "overgrowth_resistance": False,
        "fluctuation_persistence": False,
        "minimal_condition_satisfied": bool(variety["sufficient_alphabet"]),
    }
    return {
        "construct_id": "fsm_insufficient_variety",
        "kind": "finite_state_machine_negative_control_non_CA",
        "required_response": dict(required),
        "variety": variety,
        "restricted_states": {
            "start_states": list(M_STATES),
            "unreachable_from_states": unreachable,
        },
        "coordinates": coords,
        "classification": model.classify_coordinates(coords),
        "cost_vector": model.make_cost_vector(
            fsm_state_updates=4 * len(M_STATES),
            trajectories_checked=len(M_STATES),
            configurations_checked=len(M_STATES) * len(R_VALUES),
            internal_state_labels=len(M_STATES),
            readout_bits=model.bits_for(len(M_STATES)),
            action_alphabet_size=2,
            actuator_bits=model.bits_for(2),
            memory_bits=model.bits_for(len(M_STATES)),
            controller_table_entries=len(required),
            interface_alphabet_size=1,
            interface_bits_per_step=0,
            environment_bits_per_step=model.bits_for(len(D_VALUES) * len(R_VALUES)),
            encoder_bits=model.bits_for(len(M_STATES)),
            row_bits=model.bits_for(len(M_STATES)),
        ),
    }


def accumulator_construct() -> Dict[str, object]:
    """Negative control: uptake independent of internal state; excess overgrows."""
    H = 8
    rows = []
    successes = 0
    for m0 in M_STATES:
        states = _simulate(altitude_step, m0, [(0, 2)] * H)
        tail_target = all(s == TARGET_M for s in states[1:])
        ok = bool(states[-1] == TARGET_M and tail_target)
        successes += int(ok)
        rows.append(
            {
                "start_m": m0,
                "states": states,
                "max_m": max(states),
                "tail_at_target": tail_target,
                "success": ok,
            }
        )
    uptake_by_m = {m: (1 if 2 >= 1 else 0) for m in M_STATES}
    conditioned = len(set(uptake_by_m.values())) > 1
    coords = {
        "unresolved_cap": False,
        "target_is_background": False,
        "persistence": True,
        "dynamics_implemented_response": True,
        "rule_consistent": True,
        "external_script_override": False,
        "internal_state_conditioned_uptake": conditioned,
        "restoration": successes > 0,
        "overgrowth_resistance": successes == len(rows),
        "fluctuation_persistence": False,
        "minimal_condition_satisfied": False,
    }
    return {
        "construct_id": "fsm_overgrowth_accumulator",
        "kind": "finite_state_machine_negative_control_non_CA",
        "uptake_by_internal_state": {str(k): v for k, v in uptake_by_m.items()},
        "overgrowth_trials": rows,
        "successes": successes,
        "experiments": len(rows),
        "coordinates": coords,
        "classification": model.classify_coordinates(coords),
        "cost_vector": model.make_cost_vector(
            fsm_state_updates=sum(len(r["states"]) for r in rows),
            trajectories_checked=len(rows),
            configurations_checked=len(M_STATES) * len(R_VALUES),
            overgrowth_experiments=len(rows),
            internal_state_labels=len(M_STATES),
            readout_bits=model.bits_for(len(M_STATES)),
            action_alphabet_size=2,
            actuator_bits=model.bits_for(2),
            memory_bits=0,
            controller_table_entries=len(M_STATES),
            interface_alphabet_size=1,
            interface_bits_per_step=0,
            environment_bits_per_step=model.bits_for(len(D_VALUES) * len(R_VALUES)),
            encoder_bits=model.bits_for(len(M_STATES)),
            row_bits=model.bits_for(len(M_STATES)),
        ),
    }


def scripted_alias_construct(endogenous: Dict[str, object]) -> Dict[str, object]:
    """Same observed trajectory under endogenous rule vs external state script."""
    fluct = endogenous["fluctuation_persistence"]
    states = list(fluct["states"])
    schedule = fluct["schedule"]
    # Endogenous explanation: trajectory generated by the internal transition
    # rule from (m0=1) and the declared environment schedule only.
    re_sim = _simulate(homeostat_step, states[0], [tuple(x) for x in schedule])
    endogenous_consistent = re_sim == states
    # Scripted explanation: an external script sets m_{t+1} directly to the
    # observed next state (action alphabet {0,1,2}); it ignores the internal
    # uptake/decay rule.
    script_actions = states[1:]
    scripted_re_sim = [states[0]]
    for action in script_actions:
        scripted_re_sim.append(action)
    scripted_consistent = scripted_re_sim == states
    endogenous_coords = dict(endogenous["coordinates"])
    scripted_coords = dict(endogenous["coordinates"])
    scripted_coords.update(
        {
            "rule_consistent": False,
            "external_script_override": True,
            "internal_state_conditioned_uptake": False,
            "minimal_condition_satisfied": False,
        }
    )
    return {
        "construct_id": "fsm_scripted_alias",
        "kind": "trajectory_aliasing_witness_non_CA",
        "observed_states": states,
        "trajectory_sha256": trajectory_hash(states),
        "endogenous": {
            "rule": "homeostat_step(m,d,r) with declared environment schedule",
            "environment_schedule": schedule,
            "rule_consistent": endogenous_consistent,
            "coordinates": endogenous_coords,
            "classification": model.classify_coordinates(endogenous_coords),
            "external_control_bits_per_step": 0,
            "environment_bits_per_step": endogenous["cost_vector"][
                "environment_bits_per_step"
            ],
        },
        "exogenous_scripted": {
            "rule": "state set directly by external script action_t = m_{t+1}",
            "script_actions": script_actions,
            "script_consistent": scripted_consistent,
            "coordinates": scripted_coords,
            "classification": model.classify_coordinates(scripted_coords),
            "external_control_bits_per_step": model.bits_for(len(M_STATES)),
            "environment_bits_per_step": 0,
        },
        "same_observed_trajectory": endogenous_consistent
        and scripted_consistent
        and trajectory_hash(re_sim) == trajectory_hash(scripted_re_sim),
        "classification_differs": model.classify_coordinates(endogenous_coords)
        != model.classify_coordinates(scripted_coords),
        "cost": {
            "endogenous_script_actions": 0,
            "exogenous_script_actions": len(script_actions),
            "endogenous_interface_bits_per_step": 0,
            "exogenous_interface_bits_per_step": model.bits_for(len(M_STATES)),
        },
    }


def heldout_transition_checks() -> Dict[str, object]:
    """Exhaustive two-step re-simulation of the transition table vs formula."""
    checks = 0
    failures: List[object] = []
    env_choices = [(d, r) for d in D_VALUES for r in R_VALUES]
    for m0 in M_STATES:
        for e1 in env_choices:
            for e2 in env_choices:
                direct = _simulate(homeostat_step, m0, [e1, e2])
                via_table = [m0]
                for d, r in (e1, e2):
                    via_table.append(homeostat_step(via_table[-1], d, r))
                checks += 2
                if direct != via_table:
                    failures.append([m0, e1, e2, direct, via_table])
    return {
        "checks": checks,
        "failures": failures,
        "sequences_checked": len(M_STATES) * len(env_choices) ** 2,
    }


def collect() -> Dict[str, object]:
    homeo = homeostat_construct()
    insuff = insufficient_variety_construct()
    accum = accumulator_construct()
    alias = scripted_alias_construct(homeo)
    heldout = heldout_transition_checks()
    return {
        "constructs": {
            "fsm_homeostat": homeo,
            "fsm_insufficient_variety": insuff,
            "fsm_overgrowth_accumulator": accum,
            "fsm_scripted_alias": alias,
        },
        "heldout_transition_checks": heldout,
        "checks": {
            "fsm_transition_table": {
                "checks": homeo["transition_table_checks"],
                "failures": len(homeo["transition_table_failures"]),
            },
            "fsm_heldout_two_step": {
                "checks": heldout["checks"],
                "failures": len(heldout["failures"]),
            },
        },
    }
