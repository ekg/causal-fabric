"""Predicate semantics, concrete model suite and headline ledger for lane B3.

All concrete models are exact finite plants/controllers (or exact ECA probe
models) evaluated with the lane's own ``core`` functions.  No sibling-lane
imports; every simulation cap is declared and recorded.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, Iterable, List, Sequence, Tuple

from . import core

# ---------------------------------------------------------------------------
# Small evaluation helpers
# ---------------------------------------------------------------------------


def _sigma(partition: Sequence[Sequence[int]], n_states: int) -> Tuple[int, ...]:
    return core.partition_sigma(partition, n_states)


def _sensor_flags(plant: core.Plant, sigma: Sequence[int]) -> Tuple[bool, bool]:
    internal = len(set(sigma)) >= 2
    tgt = plant.target_set
    sensor = False
    for x in range(plant.n_states):
        for y in range(plant.n_states):
            if (x in tgt) != (y in tgt) and sigma[x] != sigma[y]:
                sensor = True
    return internal, sensor


def _reachable_contexts(
    plant: core.Plant,
    sigma: Sequence[int],
    ctrl: core.Controller,
    operating_states: Sequence[int],
    horizon: int = 2,
) -> List[Tuple[int, int]]:
    seen = set()
    for x in operating_states:
        for word in core.words_up_to(list(range(plant.n_disturbances)), horizon):
            states, mems = core.simulate_word(plant, sigma, ctrl, x, ctrl.c0, word)
            for s, c in zip(states, mems):
                seen.add((int(c), int(sigma[s])))
    return sorted(seen)


def _actuator_flag(required_sets: Sequence[Sequence[int]]) -> bool:
    nonempty = [sorted(set(s)) for s in required_sets if len(s) > 0]
    for i in range(len(nonempty)):
        for j in range(i + 1, len(nonempty)):
            if nonempty[i] != nonempty[j]:
                return True
    return False


def _requisite_summary(
    required_sets: Sequence[Sequence[int]],
    n_actions: int,
    contexts: int,
    used_actions_count: int,
) -> Dict[str, Any]:
    adm = [sorted(set(s)) for s in required_sets]
    masks = core.masks_from_admissible_sets(adm)
    tau = core.min_hitting_set_size(masks)
    empty_sets = sum(1 for s in adm if not s)
    if tau is None:
        holds = False
    else:
        holds = bool(tau <= n_actions and tau <= contexts and tau <= used_actions_count)
    return {
        "admissible_sets": adm,
        "masks": masks,
        "empty_admissible_sets": empty_sets,
        "tau": tau,
        "n_actions": n_actions,
        "contexts": contexts,
        "used_actions_count": used_actions_count,
        "holds": holds,
    }


def _finalize(
    model_id: str,
    kind: str,
    description: str,
    base_flags: Dict[str, bool],
    *,
    plant: core.Plant = None,
    partition: Sequence[Sequence[int]] = None,
    controller: core.Controller = None,
    specs: Dict[str, Any] = None,
    extra: Dict[str, Any] = None,
) -> Dict[str, Any]:
    pred = core.evaluate_predicate_formulas(base_flags)
    violations = core.semantic_axiom_violations(pred)
    record: Dict[str, Any] = {
        "model_id": model_id,
        "kind": kind,
        "description": description,
        "base_flags": {k: bool(base_flags[k]) for k in core.BASE_ATOMS},
        "predicates": pred,
        "axiom_violations": violations,
        "specs": specs or {},
        "extra": extra or {},
    }
    if plant is not None:
        record["plant"] = plant.to_dict()
        record["plant_sha256"] = core.sha256_json(plant.to_dict())
    if partition is not None:
        record["sensor_partition"] = [list(b) for b in partition]
    if controller is not None:
        record["controller"] = controller.to_dict()
    return record


# ---------------------------------------------------------------------------
# Synthetic finite models
# ---------------------------------------------------------------------------


def _thermostat_plant() -> core.Plant:
    # states: 0=below (damaged), 1=target, 2=over (overgrown)
    # D: 0=nominal, 1=supply (resource), 2=excess
    # U: 0=refuse, 1=uptake
    delta = [
        [[0, 0], [0, 1], [0, 1]],  # below
        [[1, 1], [1, 2], [1, 2]],  # target
        [[2, 2], [2, 2], [2, 2]],  # over
    ]
    return core.make_plant(
        "m_thermostat",
        "3-state plant below/target/over; supply repairs below, excess overgrows target",
        ("below", "target", "over"),
        ("nominal", "supply", "excess"),
        ("refuse", "uptake"),
        delta,
        target=(1,),
        damage=(0, 1, 2),
        nominal=0,
        supply=1,
        excess=2,
        load=(0, 1, 2),
    )


def evaluate_m_thermostat() -> Dict[str, Any]:
    plant = _thermostat_plant()
    partition = ((0,), (1, 2))
    sigma = _sigma(partition, plant.n_states)
    ctrl = core.memoryless_controller(2, 2, (1, 0))  # uptake at below, refuse at target/over
    nominal_only = core.check_invariance(plant, sigma, ctrl, [plant.nominal], 2)
    invariance_all = core.check_invariance(plant, sigma, ctrl, [0, 1, 2], 2)
    restore = core.check_episode(
        plant, sigma, ctrl, starts=[0], episodes=[(plant.supply,)], recovery_steps=2
    )
    excess = core.check_excess_resistance(
        plant, sigma, ctrl, plant.excess, 2, overgrowth_bound=1
    )
    fluct = core.check_episode(
        plant,
        sigma,
        ctrl,
        starts=[1],
        episodes=[(plant.supply,), (plant.excess,)],
        recovery_steps=2,
    )
    required = core.actuation_conditioned_required_sets(
        plant, [(1, 2, "stay", 1), (0, 1, "stay", 1)]
    )
    contexts = _reachable_contexts(plant, sigma, ctrl, [0, 1, 2], 2)
    used = core.used_actions(plant, sigma, ctrl, [0, 1, 2], 2)
    req = _requisite_summary(required, plant.n_actions, len(contexts), len(used))
    internal, sensor = _sensor_flags(plant, sigma)
    actuator = _actuator_flag(required)
    setpoint = (
        len(plant.target) > 0
        and len(plant.target) < plant.n_states
        and any(
            plant.step(x, plant.nominal, u) in plant.target_set
            for x in plant.target
            for u in range(plant.n_actions)
        )
    )
    overgrowth_holds = bool(
        excess["holds"] and (excess["refusal_steps"] + excess["decay_steps"]) > 0
    )
    flags = {
        "INTERNAL": internal,
        "SENSOR": sensor,
        "ACTUATOR": actuator,
        "MEMORY": False,
        "SETPOINT": setpoint,
        "PERSIST": nominal_only["holds"],
        "RESTORE": restore["holds"],
        "OVERGROWTH_RESIST": overgrowth_holds,
        "FLUCT_PERSIST": fluct["holds"],
        "REQUISITE": req["holds"],
        "EXT_CONTROL_PRESENT": False,
        "EXT_CONTROL_REQUIRED": False,
    }
    return _finalize(
        "m_thermostat",
        "synthetic_finite",
        "Memoryless 2-sensor endogenous set-point regulator (below/target/over)",
        flags,
        plant=plant,
        partition=partition,
        controller=ctrl,
        specs={
            "invariance_nominal": nominal_only,
            "invariance_all_D": invariance_all,
            "restore": restore,
            "excess": excess,
            "fluctuation": fluct,
            "requisite": req,
        },
        extra={"used_actions": used, "contexts": [list(c) for c in contexts]},
    )


def _memory_plant() -> core.Plant:
    delta = [
        [[0, 1]],  # target: keep -> target, repair -> hidden damaged (over-repair)
        [[1, 0]],  # hidden damaged: keep -> hidden, repair -> target
        [[1, 1]],  # manifest damaged: both -> hidden damaged
    ]
    return core.make_plant(
        "m_memory_required",
        "3-state plant with coarse sensor ((target,hidden),(manifest)): memoryless fails, 2-state memory works",
        ("target", "hidden_damaged", "manifest_damage"),
        ("nominal",),
        ("keep", "repair"),
        delta,
        target=(0,),
        damage=(2, 1, 2),
        nominal=0,
    )


def _memory_spec(plant: core.Plant, partition, ctrl: core.Controller) -> Dict[str, Any]:
    sigma = _sigma(partition, plant.n_states)
    inv = core.check_invariance(plant, sigma, ctrl, [plant.nominal], 3)
    rest = core.check_episode(
        plant, sigma, ctrl, starts=[2], episodes=[(plant.nominal,)], recovery_steps=3
    )
    return {"invariance": inv, "restore": rest, "holds": bool(inv["holds"] and rest["holds"])}


def evaluate_m_memory_required() -> Dict[str, Any]:
    plant = _memory_plant()
    partition = ((0, 1), (2,))
    sigma = _sigma(partition, plant.n_states)
    memoryless_results = []
    for ctrl in core.enumerate_memoryless(plant.n_actions, len(partition)):
        rec = _memory_spec(plant, partition, ctrl)
        memoryless_results.append({"controller": ctrl.to_dict(), "holds": rec["holds"]})
    memoryless_valid = sum(1 for r in memoryless_results if r["holds"])
    mem2_total = 0
    mem2_valid = []
    for ctrl in core.enumerate_mealy(plant.n_actions, len(partition), 2):
        mem2_total += 1
        rec = _memory_spec(plant, partition, ctrl)
        if rec["holds"]:
            mem2_valid.append({"controller": ctrl.to_dict(), "record": rec})
    witness_ctrl = core.Controller(
        n_mem=2,
        c0=0,
        mu=((0, 1), (0, 0)),
        lam=((0, 0), (1, 0)),
    )
    witness_spec = _memory_spec(plant, partition, witness_ctrl)
    required = core.actuation_conditioned_required_sets(
        plant, [(0, 0, "stay", 1), (1, 0, "stay", 1)]
    )
    contexts = _reachable_contexts(plant, sigma, witness_ctrl, [0, 1, 2], 2)
    used = core.used_actions(plant, sigma, witness_ctrl, [0, 1, 2], 2)
    req = _requisite_summary(required, plant.n_actions, len(contexts), len(used))
    internal, sensor = _sensor_flags(plant, sigma)
    actuator = _actuator_flag(required)
    setpoint = (
        len(plant.target) > 0
        and len(plant.target) < plant.n_states
        and any(
            plant.step(x, plant.nominal, u) in plant.target_set
            for x in plant.target
            for u in range(plant.n_actions)
        )
    )
    flags = {
        "INTERNAL": internal,
        "SENSOR": sensor,
        "ACTUATOR": actuator,
        "MEMORY": bool(memoryless_valid == 0 and len(mem2_valid) > 0),
        "SETPOINT": setpoint,
        "PERSIST": witness_spec["invariance"]["holds"],
        "RESTORE": witness_spec["restore"]["holds"],
        "OVERGROWTH_RESIST": False,
        "FLUCT_PERSIST": False,
        "REQUISITE": req["holds"],
        "EXT_CONTROL_PRESENT": False,
        "EXT_CONTROL_REQUIRED": False,
    }
    return _finalize(
        "m_memory_required",
        "synthetic_finite",
        "Coarse-sensor plant requiring 2 controller memory states for restoration",
        flags,
        plant=plant,
        partition=partition,
        controller=witness_ctrl,
        specs={
            "witness_spec": witness_spec,
            "requisite": req,
            "memoryless_scan": {
                "policies": memoryless_results,
                "valid": memoryless_valid,
            },
            "memory2_scan": {
                "controllers_scanned": mem2_total,
                "valid": len(mem2_valid),
                "canonical_witness": witness_ctrl.to_dict(),
            },
        },
        extra={"used_actions": used, "contexts": [list(c) for c in contexts]},
    )


def evaluate_m_structure_only() -> Dict[str, Any]:
    delta = [
        [[0], [1], [1]],  # below: supply/excess repair
        [[1], [1], [1]],  # target: absorbs all disturbances
        [[1], [1], [1]],  # over: decays to target
    ]
    plant = core.make_plant(
        "m_structure_only",
        "One-action structure responder: preserves/restores target with no internal readout or controller feedback",
        ("below", "target", "over"),
        ("nominal", "supply", "excess"),
        ("keep",),
        delta,
        target=(1,),
        damage=(0, 1, 1),
        nominal=0,
        supply=1,
        excess=2,
        load=(0, 1, 2),
    )
    partition = ((0, 1, 2),)
    sigma = _sigma(partition, plant.n_states)
    ctrl = core.memoryless_controller(1, 1, (0,))
    nominal_only = core.check_invariance(plant, sigma, ctrl, [plant.nominal], 2)
    invariance_all = core.check_invariance(plant, sigma, ctrl, [0, 1, 2], 2)
    restore = core.check_episode(
        plant, sigma, ctrl, starts=[0], episodes=[(plant.supply,)], recovery_steps=2
    )
    excess = core.check_excess_resistance(
        plant, sigma, ctrl, plant.excess, 2, overgrowth_bound=1
    )
    fluct = core.check_episode(
        plant,
        sigma,
        ctrl,
        starts=[1],
        episodes=[(plant.supply,), (plant.excess,)],
        recovery_steps=2,
    )
    required = core.actuation_conditioned_required_sets(
        plant, [(1, 2, "stay", 1), (0, 1, "stay", 1)]
    )
    contexts = _reachable_contexts(plant, sigma, ctrl, [0, 1, 2], 2)
    used = core.used_actions(plant, sigma, ctrl, [0, 1, 2], 2)
    req = _requisite_summary(required, plant.n_actions, len(contexts), len(used))
    internal, sensor = _sensor_flags(plant, sigma)
    actuator = _actuator_flag(required)
    setpoint = (
        len(plant.target) > 0
        and len(plant.target) < plant.n_states
        and any(
            plant.step(x, plant.nominal, u) in plant.target_set
            for x in plant.target
            for u in range(plant.n_actions)
        )
    )
    overgrowth_holds = bool(
        excess["holds"] and (excess["refusal_steps"] + excess["decay_steps"]) > 0
    )
    flags = {
        "INTERNAL": internal,
        "SENSOR": sensor,
        "ACTUATOR": actuator,
        "MEMORY": False,
        "SETPOINT": setpoint,
        "PERSIST": nominal_only["holds"],
        "RESTORE": restore["holds"],
        "OVERGROWTH_RESIST": overgrowth_holds,
        "FLUCT_PERSIST": fluct["holds"],
        "REQUISITE": req["holds"],
        "EXT_CONTROL_PRESENT": False,
        "EXT_CONTROL_REQUIRED": False,
    }
    return _finalize(
        "m_structure_only",
        "synthetic_finite",
        "Structure-level responder with RESTORE/OVERGROWTH/FLUCT true and no INTERNAL/SENSOR/ACTUATOR/FEEDBACK",
        flags,
        plant=plant,
        partition=partition,
        controller=ctrl,
        specs={
            "invariance_nominal": nominal_only,
            "invariance_all_D": invariance_all,
            "restore": restore,
            "excess": excess,
            "fluctuation": fluct,
            "requisite": req,
        },
        extra={"used_actions": used, "contexts": [list(c) for c in contexts]},
    )


def evaluate_m_wrong_polarity() -> Dict[str, Any]:
    plant = _thermostat_plant()
    partition = ((0,), (1, 2))
    sigma = _sigma(partition, plant.n_states)
    ctrl = core.memoryless_controller(2, 2, (0, 1))  # refuse at below, uptake at target (inverted)
    nominal_only = core.check_invariance(plant, sigma, ctrl, [plant.nominal], 2)
    restore = core.check_episode(
        plant, sigma, ctrl, starts=[0], episodes=[(plant.supply,)], recovery_steps=2
    )
    excess = core.check_excess_resistance(plant, sigma, ctrl, plant.excess, 2, overgrowth_bound=1)
    fluct = core.check_episode(
        plant,
        sigma,
        ctrl,
        starts=[1],
        episodes=[(plant.supply,), (plant.excess,)],
        recovery_steps=2,
    )
    required = core.actuation_conditioned_required_sets(
        plant, [(1, 2, "stay", 1), (0, 1, "stay", 1)]
    )
    contexts = _reachable_contexts(plant, sigma, ctrl, [0, 1, 2], 2)
    used = core.used_actions(plant, sigma, ctrl, [0, 1, 2], 2)
    req = _requisite_summary(required, plant.n_actions, len(contexts), len(used))
    internal, sensor = _sensor_flags(plant, sigma)
    actuator = _actuator_flag(required)
    setpoint = (
        len(plant.target) > 0
        and len(plant.target) < plant.n_states
        and any(
            plant.step(x, plant.nominal, u) in plant.target_set
            for x in plant.target
            for u in range(plant.n_actions)
        )
    )
    overgrowth_holds = bool(
        excess["holds"] and (excess["refusal_steps"] + excess["decay_steps"]) > 0
    )
    flags = {
        "INTERNAL": internal,
        "SENSOR": sensor,
        "ACTUATOR": actuator,
        "MEMORY": False,
        "SETPOINT": setpoint,
        "PERSIST": nominal_only["holds"],
        "RESTORE": restore["holds"],
        "OVERGROWTH_RESIST": overgrowth_holds,
        "FLUCT_PERSIST": fluct["holds"],
        "REQUISITE": req["holds"],
        "EXT_CONTROL_PRESENT": False,
        "EXT_CONTROL_REQUIRED": False,
    }
    return _finalize(
        "m_wrong_polarity",
        "synthetic_finite",
        "Endogenous feedback loop with inverted polarity: FEEDBACK true but restoration/overgrowth fail",
        flags,
        plant=plant,
        partition=partition,
        controller=ctrl,
        specs={
            "invariance_nominal": nominal_only,
            "restore": restore,
            "excess": excess,
            "fluctuation": fluct,
            "requisite": req,
        },
        extra={"used_actions": used, "contexts": [list(c) for c in contexts]},
    )


def evaluate_m_one_action() -> Dict[str, Any]:
    delta = [
        [[0], [1], [1]],  # below
        [[1], [2], [2]],  # target: uptake at resource/excess grows over
        [[2], [2], [2]],  # over
    ]
    plant = core.make_plant(
        "m_one_action",
        "Single action (uptake) thermostat: repairs damage but cannot refuse excess resources",
        ("below", "target", "over"),
        ("nominal", "supply", "excess"),
        ("uptake",),
        delta,
        target=(1,),
        damage=(0, 1, 2),
        nominal=0,
        supply=1,
        excess=2,
        load=(0, 1, 2),
    )
    partition = ((0, 1, 2),)
    sigma = _sigma(partition, plant.n_states)
    ctrl = core.memoryless_controller(1, 1, (0,))
    nominal_only = core.check_invariance(plant, sigma, ctrl, [plant.nominal], 2)
    restore = core.check_episode(
        plant, sigma, ctrl, starts=[0], episodes=[(plant.supply,)], recovery_steps=2
    )
    excess = core.check_excess_resistance(plant, sigma, ctrl, plant.excess, 2, overgrowth_bound=1)
    fluct = core.check_episode(
        plant,
        sigma,
        ctrl,
        starts=[1],
        episodes=[(plant.supply,), (plant.excess,)],
        recovery_steps=2,
    )
    required = core.actuation_conditioned_required_sets(
        plant, [(1, 2, "stay", 1), (0, 1, "stay", 1)]
    )
    contexts = _reachable_contexts(plant, sigma, ctrl, [0, 1, 2], 2)
    used = core.used_actions(plant, sigma, ctrl, [0, 1, 2], 2)
    req = _requisite_summary(required, plant.n_actions, len(contexts), len(used))
    internal, sensor = _sensor_flags(plant, sigma)
    actuator = _actuator_flag(required)
    setpoint = (
        len(plant.target) > 0
        and len(plant.target) < plant.n_states
        and any(
            plant.step(x, plant.nominal, u) in plant.target_set
            for x in plant.target
            for u in range(plant.n_actions)
        )
    )
    overgrowth_holds = bool(
        excess["holds"] and (excess["refusal_steps"] + excess["decay_steps"]) > 0
    )
    flags = {
        "INTERNAL": internal,
        "SENSOR": sensor,
        "ACTUATOR": actuator,
        "MEMORY": False,
        "SETPOINT": setpoint,
        "PERSIST": nominal_only["holds"],
        "RESTORE": restore["holds"],
        "OVERGROWTH_RESIST": overgrowth_holds,
        "FLUCT_PERSIST": fluct["holds"],
        "REQUISITE": req["holds"],
        "EXT_CONTROL_PRESENT": False,
        "EXT_CONTROL_REQUIRED": False,
    }
    return _finalize(
        "m_one_action",
        "synthetic_finite",
        "Single-action plant with empty target-excess admissible set; RESTORE true, OVERGROWTH false",
        flags,
        plant=plant,
        partition=partition,
        controller=ctrl,
        specs={"invariance_nominal": nominal_only, "restore": restore, "excess": excess, "fluctuation": fluct, "requisite": req},
        extra={"used_actions": used, "contexts": [list(c) for c in contexts]},
    )


def evaluate_m_restore_no_overgrowth() -> Dict[str, Any]:
    delta = [
        [[0, 0], [0, 1], [0, 1]],  # below
        [[1, 1], [1, 2], [2, 2]],  # target: excess forces overgrowth for both actions
        [[2, 2], [2, 2], [2, 2]],  # over
    ]
    plant = core.make_plant(
        "m_restore_no_overgrowth",
        "Thermostat plant with forced-growth excess: RESTORE true, OVERGROWTH_RESIST false",
        ("below", "target", "over"),
        ("nominal", "supply", "excess"),
        ("refuse", "uptake"),
        delta,
        target=(1,),
        damage=(0, 1, 2),
        nominal=0,
        supply=1,
        excess=2,
        load=(0, 1, 2),
    )
    partition = ((0,), (1, 2))
    sigma = _sigma(partition, plant.n_states)
    ctrl = core.memoryless_controller(2, 2, (1, 0))
    nominal_only = core.check_invariance(plant, sigma, ctrl, [plant.nominal], 2)
    restore = core.check_episode(
        plant, sigma, ctrl, starts=[0], episodes=[(plant.supply,)], recovery_steps=2
    )
    excess = core.check_excess_resistance(plant, sigma, ctrl, plant.excess, 2, overgrowth_bound=1)
    fluct = core.check_episode(
        plant,
        sigma,
        ctrl,
        starts=[1],
        episodes=[(plant.supply,), (plant.excess,)],
        recovery_steps=2,
    )
    required = core.actuation_conditioned_required_sets(
        plant, [(1, 2, "stay", 1), (0, 1, "stay", 1)]
    )
    contexts = _reachable_contexts(plant, sigma, ctrl, [0, 1, 2], 2)
    used = core.used_actions(plant, sigma, ctrl, [0, 1, 2], 2)
    req = _requisite_summary(required, plant.n_actions, len(contexts), len(used))
    internal, sensor = _sensor_flags(plant, sigma)
    actuator = _actuator_flag(required)
    setpoint = (
        len(plant.target) > 0
        and len(plant.target) < plant.n_states
        and any(
            plant.step(x, plant.nominal, u) in plant.target_set
            for x in plant.target
            for u in range(plant.n_actions)
        )
    )
    overgrowth_holds = bool(
        excess["holds"] and (excess["refusal_steps"] + excess["decay_steps"]) > 0
    )
    flags = {
        "INTERNAL": internal,
        "SENSOR": sensor,
        "ACTUATOR": actuator,
        "MEMORY": False,
        "SETPOINT": setpoint,
        "PERSIST": nominal_only["holds"],
        "RESTORE": restore["holds"],
        "OVERGROWTH_RESIST": overgrowth_holds,
        "FLUCT_PERSIST": fluct["holds"],
        "REQUISITE": req["holds"],
        "EXT_CONTROL_PRESENT": False,
        "EXT_CONTROL_REQUIRED": False,
    }
    return _finalize(
        "m_restore_no_overgrowth",
        "synthetic_finite",
        "Forced-growth excess: endogenous feedback + RESTORE but OVERGROWTH_RESIST/FLUCT false",
        flags,
        plant=plant,
        partition=partition,
        controller=ctrl,
        specs={"invariance_nominal": nominal_only, "restore": restore, "excess": excess, "fluctuation": fluct, "requisite": req},
        extra={"used_actions": used, "contexts": [list(c) for c in contexts]},
    )


def _shock_plant(model_id: str, description: str, forced_excess: bool) -> core.Plant:
    # D: 0=nominal, 1=supply, 2=excess, 3=shock (external damage-like disturbance)
    if forced_excess:
        target_excess = [2, 2]
    else:
        target_excess = [0, 2]
    delta = [
        [[0, 0], [0, 2] if not forced_excess else [0, 2], target_excess, [1, 1]],  # target
        [[1, 1], [1, 0], [1, 0], [1, 1]],  # below
        [[2, 2], [2, 2], [2, 2], [2, 2]],  # over
    ]
    return core.make_plant(
        model_id,
        description,
        ("target", "below", "over"),
        ("nominal", "supply", "excess", "shock"),
        ("refuse", "uptake"),
        delta,
        target=(0,),
        damage=(1, 1, 2),
        nominal=0,
        supply=1,
        excess=2,
        load=(1, 0, 2),
    )


def evaluate_m_excess_ok_shock_fail() -> Dict[str, Any]:
    plant = _shock_plant(
        "m_excess_ok_shock_fail",
        "Excess refused at target but shock disturbances are not repaired under nominal recovery",
        forced_excess=False,
    )
    partition = ((0,), (1, 2))
    sigma = _sigma(partition, plant.n_states)
    ctrl = core.memoryless_controller(2, 2, (0, 1))  # refuse at target, uptake below/over
    nominal_only = core.check_invariance(plant, sigma, ctrl, [plant.nominal], 2)
    restore = core.check_episode(
        plant, sigma, ctrl, starts=[1], episodes=[(plant.supply,)], recovery_steps=2
    )
    excess = core.check_excess_resistance(plant, sigma, ctrl, plant.excess, 2, overgrowth_bound=1)
    fluct = core.check_episode(
        plant, sigma, ctrl, starts=[0], episodes=[(3,)], recovery_steps=2
    )
    required = core.actuation_conditioned_required_sets(plant, [(0, 2, "stay", 1), (1, 1, "stay", 1)])
    contexts = _reachable_contexts(plant, sigma, ctrl, [0, 1, 2], 2)
    used = core.used_actions(plant, sigma, ctrl, [0, 1, 2], 2)
    req = _requisite_summary(required, plant.n_actions, len(contexts), len(used))
    internal, sensor = _sensor_flags(plant, sigma)
    actuator = _actuator_flag(required)
    setpoint = (
        len(plant.target) > 0
        and len(plant.target) < plant.n_states
        and any(plant.step(x, plant.nominal, u) in plant.target_set for x in plant.target for u in range(plant.n_actions))
    )
    overgrowth_holds = bool(
        excess["holds"] and (excess["refusal_steps"] + excess["decay_steps"]) > 0
    )
    flags = {
        "INTERNAL": internal,
        "SENSOR": sensor,
        "ACTUATOR": actuator,
        "MEMORY": False,
        "SETPOINT": setpoint,
        "PERSIST": nominal_only["holds"],
        "RESTORE": restore["holds"],
        "OVERGROWTH_RESIST": overgrowth_holds,
        "FLUCT_PERSIST": fluct["holds"],
        "REQUISITE": req["holds"],
        "EXT_CONTROL_PRESENT": False,
        "EXT_CONTROL_REQUIRED": False,
    }
    return _finalize(
        "m_excess_ok_shock_fail",
        "synthetic_finite",
        "Excess-resistant endogenous regulator whose fluctuation episode fails (OVERGROWTH true, FLUCT false)",
        flags,
        plant=plant,
        partition=partition,
        controller=ctrl,
        specs={"invariance_nominal": nominal_only, "restore": restore, "excess": excess, "fluctuation": fluct, "requisite": req},
        extra={"used_actions": used, "contexts": [list(c) for c in contexts]},
    )


def evaluate_m_fluct_no_overgrowth() -> Dict[str, Any]:
    plant = _shock_plant(
        "m_fluct_no_overgrowth",
        "Forced-growth excess plant with a supply-recoverable shock episode: FLUCT true, OVERGROWTH false",
        forced_excess=True,
    )
    partition = ((0, 2), (1,))
    sigma = _sigma(partition, plant.n_states)
    ctrl = core.memoryless_controller(2, 2, (0, 1))  # refuse at {target,over}, uptake below
    nominal_only = core.check_invariance(plant, sigma, ctrl, [plant.nominal], 2)
    restore = core.check_episode(
        plant, sigma, ctrl, starts=[1], episodes=[(plant.supply,)], recovery_steps=2
    )
    excess = core.check_excess_resistance(plant, sigma, ctrl, plant.excess, 2, overgrowth_bound=1)
    fluct = core.check_episode(
        plant,
        sigma,
        ctrl,
        starts=[0],
        episodes=[(3, plant.supply)],
        recovery_steps=2,
    )
    required = core.actuation_conditioned_required_sets(plant, [(0, 2, "stay", 1), (1, 1, "stay", 1)])
    contexts = _reachable_contexts(plant, sigma, ctrl, [0, 1, 2], 2)
    used = core.used_actions(plant, sigma, ctrl, [0, 1, 2], 2)
    req = _requisite_summary(required, plant.n_actions, len(contexts), len(used))
    internal, sensor = _sensor_flags(plant, sigma)
    actuator = _actuator_flag(required)
    setpoint = (
        len(plant.target) > 0
        and len(plant.target) < plant.n_states
        and any(plant.step(x, plant.nominal, u) in plant.target_set for x in plant.target for u in range(plant.n_actions))
    )
    overgrowth_holds = bool(
        excess["holds"] and (excess["refusal_steps"] + excess["decay_steps"]) > 0
    )
    flags = {
        "INTERNAL": internal,
        "SENSOR": sensor,
        "ACTUATOR": actuator,
        "MEMORY": False,
        "SETPOINT": setpoint,
        "PERSIST": nominal_only["holds"],
        "RESTORE": restore["holds"],
        "OVERGROWTH_RESIST": overgrowth_holds,
        "FLUCT_PERSIST": fluct["holds"],
        "REQUISITE": req["holds"],
        "EXT_CONTROL_PRESENT": False,
        "EXT_CONTROL_REQUIRED": False,
    }
    return _finalize(
        "m_fluct_no_overgrowth",
        "synthetic_finite",
        "Supply-recoverable shock fluctuations with forced-growth excess (FLUCT true, OVERGROWTH false)",
        flags,
        plant=plant,
        partition=partition,
        controller=ctrl,
        specs={"invariance_nominal": nominal_only, "restore": restore, "excess": excess, "fluctuation": fluct, "requisite": req},
        extra={"used_actions": used, "contexts": [list(c) for c in contexts]},
    )


def evaluate_m_exogenous_scripted() -> Dict[str, Any]:
    delta = [
        [[0, 2]],  # target: keep->target, repair->broken
        [[1, 0]],  # damaged: keep->damaged, repair->target
        [[2, 2]],  # broken: absorbing
    ]
    plant = core.make_plant(
        "m_exogenous_scripted",
        "2-action plant with constant internal sensor: autonomous controller cannot repair; external script action can",
        ("target", "damaged", "broken"),
        ("nominal",),
        ("keep", "repair"),
        delta,
        target=(0,),
        damage=(1, 1, 2),
        nominal=0,
    )
    partition = ((0, 1, 2),)
    sigma = _sigma(partition, plant.n_states)
    ctrl = core.memoryless_controller(2, 1, (0,))  # keep only
    nominal_only = core.check_invariance(plant, sigma, ctrl, [plant.nominal], 3)
    restore_auto = core.check_episode(
        plant, sigma, ctrl, starts=[1], episodes=[(plant.nominal,)], recovery_steps=2
    )
    # External control ablation: external actuator overrides action at t=0 on damaged state.
    ext_traj = [1]
    x = 1
    ext_actions = []
    for t in range(3):
        if t == 0 and x == 1:
            u = 1  # external repair override
            ext_actions.append("repair")
        else:
            u = 0
            ext_actions.append("keep")
        x = plant.step(x, plant.nominal, u)
        ext_traj.append(x)
    restore_external = {"trajectory": [plant.states[s] for s in ext_traj], "actions": ext_actions, "holds": ext_traj[-1] == 0}
    # Exact endogenous controller scan with the declared constant sensor up to |C|<=3.
    endogenous_scan = {}
    for n_mem in (1, 2, 3):
        total = 0
        valid = 0
        for c2 in core.enumerate_mealy(plant.n_actions, 1, n_mem):
            total += 1
            inv = core.check_invariance(plant, sigma, c2, [plant.nominal], 3)
            rest = core.check_episode(plant, sigma, c2, starts=[1], episodes=[(plant.nominal,)], recovery_steps=2)
            if inv["holds"] and rest["holds"]:
                valid += 1
        endogenous_scan[str(n_mem)] = {"controllers_scanned": total, "valid": valid}
    required = core.actuation_conditioned_required_sets(plant, [(0, 0, "stay", 1), (1, 0, "stay", 1)])
    contexts = _reachable_contexts(plant, sigma, ctrl, [0, 1, 2], 2)
    used = core.used_actions(plant, sigma, ctrl, [0, 1, 2], 2)
    req = _requisite_summary(required, plant.n_actions, len(contexts), len(used))
    internal, sensor = _sensor_flags(plant, sigma)
    actuator = _actuator_flag(required)
    setpoint = (
        len(plant.target) > 0
        and len(plant.target) < plant.n_states
        and any(plant.step(x, plant.nominal, u) in plant.target_set for x in plant.target for u in range(plant.n_actions))
    )
    ext_required = bool(restore_external["holds"] and not restore_auto["holds"])
    flags = {
        "INTERNAL": internal,
        "SENSOR": sensor,
        "ACTUATOR": actuator,
        "MEMORY": False,
        "SETPOINT": setpoint,
        "PERSIST": nominal_only["holds"],
        "RESTORE": restore_auto["holds"],
        "OVERGROWTH_RESIST": False,
        "FLUCT_PERSIST": False,
        "REQUISITE": req["holds"],
        "EXT_CONTROL_PRESENT": True,
        "EXT_CONTROL_REQUIRED": ext_required,
    }
    return _finalize(
        "m_exogenous_scripted",
        "synthetic_finite",
        "Externally scripted repair: autonomous RESTORE false, external action restores; EXOGENOUS true",
        flags,
        plant=plant,
        partition=partition,
        controller=ctrl,
        specs={
            "invariance_nominal": nominal_only,
            "restore_autonomous": restore_auto,
            "restore_with_external": restore_external,
            "endogenous_constant_sensor_scan": endogenous_scan,
            "requisite": req,
        },
        extra={"used_actions": used, "contexts": [list(c) for c in contexts]},
    )


def evaluate_m_ca_rule54_uptake() -> Dict[str, Any]:
    """Exact Rule-54 N=7 probe reproducing the CA internal-conditioned response witness."""
    rule = 54
    n = 7
    rows = {"off": core.word_to_bits("0000000"), "on": core.word_to_bits("1000000")}
    obs = {}
    for name, row in rows.items():
        base = core.eca_step_bits(row, rule)
        supplied = list(row)
        supplied[2] ^= 1
        supplied = core.eca_step_bits(tuple(supplied), rule)
        obs[name] = {
            "none_obs": base[1],
            "supply_obs": supplied[1],
            "raw_delta_none": base[1] - row[1],
            "raw_delta_supply": supplied[1] - row[1],
        }
    response = {}
    for name, o in obs.items():
        response[name] = {
            "none": o["raw_delta_none"] - o["raw_delta_none"],
            "supply": o["raw_delta_supply"] - o["raw_delta_none"],
        }
    conditioned = any(response[a]["supply"] != response[b]["supply"] for a in response for b in response)
    internal = True
    sensor = conditioned
    actuator = conditioned
    flags = {
        "INTERNAL": internal,
        "SENSOR": sensor,
        "ACTUATOR": actuator,
        "MEMORY": False,
        "SETPOINT": False,
        "PERSIST": False,
        "RESTORE": False,
        "OVERGROWTH_RESIST": False,
        "FLUCT_PERSIST": False,
        "REQUISITE": False,
        "EXT_CONTROL_PRESENT": False,
        "EXT_CONTROL_REQUIRED": False,
    }
    return _finalize(
        "m_ca_rule54_uptake",
        "eca_probe",
        "Rule 54 N=7 zero-background CA probe: internal-state-conditioned response to cell-2 supply",
        flags,
        specs={
            "rule": rule,
            "width": n,
            "observations": obs,
            "response_table": response,
            "conditioned_response": conditioned,
        },
    )


def concrete_models() -> List[Dict[str, Any]]:
    return [
        evaluate_m_thermostat(),
        evaluate_m_memory_required(),
        evaluate_m_structure_only(),
        evaluate_m_wrong_polarity(),
        evaluate_m_one_action(),
        evaluate_m_restore_no_overgrowth(),
        evaluate_m_excess_ok_shock_fail(),
        evaluate_m_fluct_no_overgrowth(),
        evaluate_m_exogenous_scripted(),
        evaluate_m_ca_rule54_uptake(),
    ]


# ---------------------------------------------------------------------------
# Headline ledger (implications and non-implications)
# ---------------------------------------------------------------------------

HEADLINE_LEDGER: List[Tuple[Tuple[str, ...], str]] = [
    # valid definitional / semantic implications
    (("FEEDBACK",), "SENSOR"),
    (("FEEDBACK",), "ACTUATOR"),
    (("FEEDBACK",), "INTERNAL"),
    (("ENDOGENOUS",), "FEEDBACK"),
    (("ENDOGENOUS",), "SENSOR"),
    (("ENDOGENOUS",), "ACTUATOR"),
    (("EXOGENOUS",), "EXT_CONTROL_PRESENT"),
    (("EXOGENOUS",), "EXT_CONTROL_REQUIRED"),
    (("PERSIST_ONLY",), "PERSIST"),
    (("MAINTAIN",), "PERSIST"),
    (("MAINTAIN",), "RESTORE"),
    (("MAINTAIN",), "OVERGROWTH_RESIST"),
    (("MAINTAIN",), "FLUCT_PERSIST"),
    (("MAINTAIN",), "SETPOINT"),
    (("HOMEOSTATIC_REGULATION",), "MAINTAIN"),
    (("HOMEOSTATIC_REGULATION",), "ENDOGENOUS"),
    (("HOMEOSTATIC_REGULATION",), "REQUISITE"),
    (("HOMEOSTATIC_REGULATION",), "RESTORE"),
    (("HOMEOSTATIC_REGULATION",), "FLUCT_PERSIST"),
    (("PERSIST",), "SETPOINT"),
    (("MEMORY",), "INTERNAL"),
    (("SENSOR",), "INTERNAL"),
    (("EXT_CONTROL_REQUIRED",), "EXT_CONTROL_PRESENT"),
    # non-implications with concrete countermodels
    (("PERSIST",), "HOMEOSTATIC_REGULATION"),
    (("PERSIST",), "ENDOGENOUS"),
    (("RESTORE",), "ENDOGENOUS"),
    (("RESTORE",), "FEEDBACK"),
    (("OVERGROWTH_RESIST",), "FLUCT_PERSIST"),
    (("FLUCT_PERSIST",), "OVERGROWTH_RESIST"),
    (("ENDOGENOUS",), "RESTORE"),
    (("ENDOGENOUS",), "OVERGROWTH_RESIST"),
    (("ENDOGENOUS",), "REQUISITE"),
    (("REQUISITE",), "RESTORE"),
    (("REQUISITE",), "ENDOGENOUS"),
    (("FEEDBACK",), "HOMEOSTATIC_REGULATION"),
    (("SENSOR",), "ACTUATOR"),
    (("ACTUATOR",), "SENSOR"),
    (("MEMORY",), "HOMEOSTATIC_REGULATION"),
    (("EXOGENOUS",), "ENDOGENOUS"),
    (("EXOGENOUS",), "HOMEOSTATIC_REGULATION"),
    (("MAINTAIN",), "HOMEOSTATIC_REGULATION"),
    (("MAINTAIN",), "ENDOGENOUS"),
    (("PERSIST", "RESTORE", "OVERGROWTH_RESIST", "FLUCT_PERSIST"), "ENDOGENOUS"),
    (("ENDOGENOUS", "REQUISITE", "RESTORE", "OVERGROWTH_RESIST"), "FLUCT_PERSIST"),
]


def evaluate_headline_ledger(
    models: Sequence[Dict[str, Any]], truth: Dict[str, Any]
) -> Dict[str, Any]:
    admissible_base = []
    for bits in product([False, True], repeat=len(core.BASE_ATOMS)):
        assign = dict(zip(core.BASE_ATOMS, bits))
        pred = core.evaluate_predicate_formulas(assign)
        if not core.semantic_axiom_violations(pred):
            admissible_base.append(pred)
    entries = []
    valid_count = 0
    invalid_count = 0
    invalid_covered = 0
    for antecedents, consequent in HEADLINE_LEDGER:
        # truth-table status of conjunction antecedent
        tt_valid = True
        for m in admissible_base:
            if all(m[a] for a in antecedents) and not m[consequent]:
                tt_valid = False
                break
        concrete_countermodels = []
        for m in models:
            if all(m["predicates"][a] for a in antecedents) and not m["predicates"][consequent]:
                concrete_countermodels.append(m["model_id"])
        entry = {
            "antecedents": list(antecedents),
            "consequent": consequent,
            "truth_table_valid": tt_valid,
            "concrete_countermodels": concrete_countermodels,
        }
        if tt_valid:
            valid_count += 1
            if concrete_countermodels:
                entry["status"] = "valid_with_concrete_violation"
            else:
                entry["status"] = "valid_no_concrete_violation"
        else:
            invalid_count += 1
            if concrete_countermodels:
                invalid_covered += 1
                entry["status"] = "invalid_covered"
            else:
                entry["status"] = "invalid_uncovered"
        entries.append(entry)
    valid_with_concrete = sum(
        1 for e in entries if e["truth_table_valid"] and e["concrete_countermodels"]
    )
    return {
        "entries": entries,
        "entry_count": len(entries),
        "valid_entries": valid_count,
        "invalid_entries": invalid_count,
        "invalid_covered_by_concrete": invalid_covered,
        "valid_entries_with_concrete_violation": valid_with_concrete,
        "all_invalid_covered": invalid_covered == invalid_count,
        "all_valid_no_concrete_violation": valid_with_concrete == 0,
    }


def evaluate_all() -> Dict[str, Any]:
    models = concrete_models()
    truth = core.truth_table_summary()
    ledger = evaluate_headline_ledger(models, truth)
    axiom_violations = sum(len(m["axiom_violations"]) for m in models)
    return {
        "truth_table": truth,
        "concrete_models": models,
        "concrete_model_count": len(models),
        "axiom_violations_total": axiom_violations,
        "headline_ledger": ledger,
    }
