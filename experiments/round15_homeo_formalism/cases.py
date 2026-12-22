"""Synthetic exact reference schemas and witnesses for Round-15 lane A1.

Every model is fully declarative (JSON-safe): finite-control transition tables
are materialized from explicit Python functions over the declared finite
alphabets, and ECA ring models use the project rule/background conventions.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Sequence, Tuple

ENV_LEVELS: Dict[str, int] = {"none": 0, "nominal": 1, "excess": 2}
STRUCTURE_LEVELS: List[int] = [0, 1, 2, 3, 4]
MEMORY_STATES: List[str] = ["H", "S"]


def transition_table(
    fn: Callable[[int, str, str], Tuple[int, str]],
    structure_levels: Sequence[int] = STRUCTURE_LEVELS,
    memory_states: Sequence[str] = MEMORY_STATES,
    env_levels: Sequence[str] = tuple(ENV_LEVELS.keys()),
) -> Dict[str, List[Any]]:
    table: Dict[str, List[Any]] = {}
    for w in structure_levels:
        for m in memory_states:
            for e in env_levels:
                w2, m2 = fn(w, m, e)
                table[f"{w}|{m}|{e}"] = [w2, m2]
    return table


def _finite_model(
    model_id: str,
    description: str,
    fn: Callable[[int, str, str], Tuple[int, str]],
    *,
    target_class: Dict[str, Any],
    initial_state: Sequence[Any],
    schedules: Dict[str, Any],
    has_uptake_channel: bool,
    uptake_probe: Dict[str, Any] | None = None,
    overgrowth_bound: int = 2,
    nominal_env: str = "nominal",
) -> Dict[str, Any]:
    model: Dict[str, Any] = {
        "id": model_id,
        "kind": "finite_control",
        "description": description,
        "structure_levels": list(STRUCTURE_LEVELS),
        "memory_states": list(MEMORY_STATES),
        "env_levels": dict(ENV_LEVELS),
        "nominal_env": nominal_env,
        "target_class": target_class,
        "overgrowth_bound": overgrowth_bound,
        "initial_state": list(initial_state),
        "transition": transition_table(fn),
        "has_uptake_channel": has_uptake_channel,
        "schedules": schedules,
    }
    if uptake_probe is not None:
        model["uptake_probe"] = uptake_probe
    return model


# ---------------------------------------------------------------------------
# Transition functions
# ---------------------------------------------------------------------------


def _positive_transition(w: int, m: str, e: str) -> Tuple[int, str]:
    """Homeostat: memory-gated uptake toward set-point 2, starvation leak, excess decay."""
    s = ENV_LEVELS[e]
    if s == 0 and w > 0:
        w_leak = w - 1
    elif w > 2:
        w_leak = w - 1
    else:
        w_leak = w
    if s > 0 and m == "H" and w_leak < 2:
        w_new = min(w_leak + 1, max(STRUCTURE_LEVELS))
    else:
        w_new = w_leak
    m_new = "H" if w_new < 2 else "S"
    return (w_new, m_new)


def _structure_only_transition(w: int, m: str, e: str) -> Tuple[int, str]:
    """Supply-driven uptake gated on structure alone (memory is only a readout)."""
    s = ENV_LEVELS[e]
    if s == 0 and w > 0:
        w_leak = w - 1
    elif w > 2:
        w_leak = w - 1
    else:
        w_leak = w
    if s > 0 and w_leak < 2:
        w_new = min(w_leak + 1, max(STRUCTURE_LEVELS))
    else:
        w_new = w_leak
    m_new = "H" if w_new < 2 else "S"
    return (w_new, m_new)


def _no_sensor_transition(w: int, m: str, e: str) -> Tuple[int, str]:
    """Internal memory gates uptake but never updates from structure (no sensor edge)."""
    s = ENV_LEVELS[e]
    if s == 0 and w > 0:
        w_leak = w - 1
    elif w > 2:
        w_leak = w - 1
    else:
        w_leak = w
    if s > 0 and m == "H" and w_leak < 2:
        w_new = min(w_leak + 1, max(STRUCTURE_LEVELS))
    else:
        w_new = w_leak
    return (w_new, m)


def _overgrowth_susceptible_transition(w: int, m: str, e: str) -> Tuple[int, str]:
    """No set-point: memory-gated uptake can grow past structure 2."""
    s = ENV_LEVELS[e]
    if s > 0 and m == "H":
        w_new = min(w + 1, max(STRUCTURE_LEVELS))
    else:
        w_new = w
    m_new = "H" if w_new < 3 else "S"
    return (w_new, m_new)


def _fluct_no_overgrowth_transition(w: int, m: str, e: str) -> Tuple[int, str]:
    """Starvation-recovering responder that has no upper saturation under nominal/excess supply."""
    s = ENV_LEVELS[e]
    if s == 0 and w > 0:
        w_leak = w - 1
    else:
        w_leak = w
    if s > 0 and w_leak < 3:
        w_new = min(w_leak + 1, max(STRUCTURE_LEVELS))
    else:
        w_new = w_leak
    m_new = "H" if w_new < 2 else "S"
    return (w_new, m_new)


def _forced_leak_transition(w: int, m: str, e: str) -> Tuple[int, str]:
    """Uncontrolled leak; environment and memory cannot act on structure."""
    w_new = max(w - 1, 0)
    m_new = "H" if w_new < 2 else "S"
    return (w_new, m_new)


def _external_restore_transition(w: int, m: str, e: str) -> Tuple[int, str]:
    """Internal gating with a declared w==0 dead zone: damage to 0 cannot self-restore."""
    s = ENV_LEVELS[e]
    if s == 0 and w > 0:
        w_leak = w - 1
    elif w > 2:
        w_leak = w - 1
    else:
        w_leak = w
    if w > 0 and s > 0 and m == "H" and w_leak < 2:
        w_new = min(w_leak + 1, max(STRUCTURE_LEVELS))
    else:
        w_new = w_leak
    m_new = "H" if w_new < 2 else "S"
    return (w_new, m_new)


# ---------------------------------------------------------------------------
# Shared schedule templates
# ---------------------------------------------------------------------------


def _persist_schedule(horizon: int = 8, initial_state: Sequence[Any] | None = None) -> Dict[str, Any]:
    sched: Dict[str, Any] = {"env_sequence": ["nominal"] * horizon, "horizon": horizon}
    if initial_state is not None:
        sched["initial_state"] = list(initial_state)
    return sched


def _damage_trials(
    trials: Sequence[Dict[str, Any]] | None = None, horizon: int = 10
) -> List[Dict[str, Any]]:
    if trials is not None:
        return list(trials)
    return [
        {
            "id": "drop_to_0_at_t2",
            "time": 2,
            "event": {"kind": "set_structure", "value": 0},
            "env_sequence": ["nominal"] * horizon,
            "horizon": horizon,
            "recovery_T": 4,
        },
        {
            "id": "drop_to_1_at_t2",
            "time": 2,
            "event": {"kind": "set_structure", "value": 1},
            "env_sequence": ["nominal"] * horizon,
            "horizon": horizon,
            "recovery_T": 4,
        },
    ]


def _excess_schedule(horizon: int = 8) -> Dict[str, Any]:
    return {"env_sequence": ["excess"] * horizon, "horizon": horizon}


def _standard_fluctuation_episodes() -> List[Dict[str, Any]]:
    return [
        {
            "id": "double_starvation_then_nominal",
            "disturbance": ["none", "none"],
            "recovery_steps": 3,
            "recovery_T": 2,
        },
        {
            "id": "double_excess_then_nominal",
            "disturbance": ["excess", "excess"],
            "recovery_steps": 2,
            "recovery_T": 1,
        },
        {
            "id": "starvation_then_excess",
            "disturbance": ["none", "excess"],
            "recovery_steps": 3,
            "recovery_T": 2,
        },
    ]


def _standard_uptake_probe(structure: int = 1) -> Dict[str, Any]:
    return {
        "structure": structure,
        "memory_states": list(MEMORY_STATES),
        "supply_levels": list(ENV_LEVELS.keys()),
        "baseline_supply": "none",
        "steps": 1,
    }


# ---------------------------------------------------------------------------
# Reference models
# ---------------------------------------------------------------------------


def endogenous_positive() -> Dict[str, Any]:
    return _finite_model(
        "M_ENDO_POS",
        "Positive endogenous homeostat: memory-gated uptake toward set-point 2, starvation leak, excess decay/refusal, sensor-memory loop.",
        _positive_transition,
        target_class={"kind": "structure_equals", "value": 2},
        initial_state=[2, "S"],
        schedules={
            "persist": _persist_schedule(8),
            "damage_trials": _damage_trials(),
            "excess": _excess_schedule(8),
            "fluctuation": {"episodes": _standard_fluctuation_episodes()},
            "external_control": [],
        },
        has_uptake_channel=True,
        uptake_probe=_standard_uptake_probe(1),
    )


def persist_only_fixed() -> Dict[str, Any]:
    return _finite_model(
        "M_PERSIST_FIXED",
        "Persistence-only fixed structure: target fixed, no uptake channel, no damage restoration, no response.",
        lambda w, m, e: (w, m),
        target_class={"kind": "structure_equals", "value": 2},
        initial_state=[2, "S"],
        schedules={
            "persist": _persist_schedule(8),
            "damage_trials": _damage_trials(),
            "excess": _excess_schedule(6),
            "fluctuation": {"episodes": _standard_fluctuation_episodes()},
            "external_control": [],
        },
        has_uptake_channel=False,
    )


def structure_only() -> Dict[str, Any]:
    return _finite_model(
        "M_STRUCTURE_ONLY",
        "Structure-gated responder: supply-driven saturation/repair without internal-state conditioning or sensor loop.",
        _structure_only_transition,
        target_class={"kind": "structure_equals", "value": 2},
        initial_state=[2, "S"],
        schedules={
            "persist": _persist_schedule(8),
            "damage_trials": _damage_trials(),
            "excess": _excess_schedule(8),
            "fluctuation": {"episodes": _standard_fluctuation_episodes()},
            "external_control": [],
        },
        has_uptake_channel=True,
        uptake_probe=_standard_uptake_probe(1),
    )


def no_sensor() -> Dict[str, Any]:
    return _finite_model(
        "M_NO_SENSOR",
        "Internal gating without sensing: uptake conditioned on memory but memory never updates from structure (open loop).",
        _no_sensor_transition,
        target_class={"kind": "structure_equals", "value": 2},
        initial_state=[2, "H"],
        schedules={
            "persist": _persist_schedule(8),
            "damage_trials": _damage_trials(),
            "excess": _excess_schedule(8),
            "fluctuation": {"episodes": _standard_fluctuation_episodes()},
            "external_control": [],
        },
        has_uptake_channel=True,
        uptake_probe=_standard_uptake_probe(1),
    )


def overgrowth_susceptible() -> Dict[str, Any]:
    return _finite_model(
        "M_OVERGROWTH_SUSCEPTIBLE",
        "Internal feedback without a set-point: memory-gated uptake grows past structure 2 under nominal/excess supply.",
        _overgrowth_susceptible_transition,
        target_class={"kind": "structure_equals", "value": 2},
        initial_state=[2, "H"],
        schedules={
            "persist": _persist_schedule(8),
            "damage_trials": _damage_trials(),
            "excess": _excess_schedule(8),
            "fluctuation": {
                "episodes": [
                    {
                        "id": "single_starvation_then_nominal",
                        "disturbance": ["none"],
                        "recovery_steps": 2,
                        "recovery_T": 1,
                    }
                ]
            },
            "external_control": [],
        },
        has_uptake_channel=True,
        uptake_probe=_standard_uptake_probe(1),
    )


def slow_recovery() -> Dict[str, Any]:
    return _finite_model(
        "M_SLOW_RECOVERY",
        "Structure-gated responder with a fluctuation episode whose recovery exceeds the declared recovery_T tolerance.",
        _structure_only_transition,
        target_class={"kind": "structure_equals", "value": 2},
        initial_state=[2, "S"],
        schedules={
            "persist": _persist_schedule(8),
            "damage_trials": _damage_trials(horizon=8),
            "excess": _excess_schedule(8),
            "fluctuation": {
                "episodes": [
                    {
                        "id": "triple_starvation_slow_recovery",
                        "disturbance": ["none", "none", "none"],
                        "recovery_steps": 3,
                        "recovery_T": 1,
                    }
                ]
            },
            "external_control": [],
        },
        has_uptake_channel=True,
        uptake_probe=_standard_uptake_probe(1),
    )


def fluct_no_overgrowth() -> Dict[str, Any]:
    return _finite_model(
        "M_FLUCT_NO_OVERGROWTH",
        "Starvation-recovering responder without upper saturation: recovers from a short starvation episode but grows past target under excess supply.",
        _fluct_no_overgrowth_transition,
        target_class={"kind": "structure_equals", "value": 2},
        initial_state=[2, "S"],
        schedules={
            "persist": _persist_schedule(8),
            "damage_trials": _damage_trials(horizon=8),
            "excess": _excess_schedule(8),
            "fluctuation": {
                "episodes": [
                    {
                        "id": "single_starvation_short_recovery",
                        "disturbance": ["none"],
                        "recovery_steps": 1,
                        "recovery_T": 1,
                    }
                ]
            },
            "external_control": [],
        },
        has_uptake_channel=True,
        uptake_probe=_standard_uptake_probe(1),
    )


def exogenous_forced() -> Dict[str, Any]:
    events = [{"t": t, "kind": "set_structure", "value": 2} for t in range(1, 13)]
    return _finite_model(
        "M_EXOGENOUS_FORCED",
        "Externally forced target: structure leaks and only an external control schedule holds/writes target state.",
        _forced_leak_transition,
        target_class={"kind": "structure_equals", "value": 2},
        initial_state=[2, "S"],
        schedules={
            "persist": _persist_schedule(8),
            "damage_trials": _damage_trials(),
            "excess": _excess_schedule(8),
            "fluctuation": {"episodes": _standard_fluctuation_episodes()},
            "external_control": events,
        },
        has_uptake_channel=False,
    )


def external_restore() -> Dict[str, Any]:
    return _finite_model(
        "M_EXTERNAL_RESTORE",
        "Internal feedback with a declared w==0 dead zone: autonomous persist/overgrowth/fluctuation hold, but restoration to target requires an external actuator.",
        _external_restore_transition,
        target_class={"kind": "structure_equals", "value": 2},
        initial_state=[2, "S"],
        schedules={
            "persist": _persist_schedule(8),
            "damage_trials": _damage_trials(),
            "excess": _excess_schedule(8),
            "fluctuation": {
                "episodes": [
                    {
                        "id": "single_starvation_then_nominal",
                        "disturbance": ["none"],
                        "recovery_steps": 2,
                        "recovery_T": 1,
                    },
                    {
                        "id": "double_excess_then_nominal",
                        "disturbance": ["excess", "excess"],
                        "recovery_steps": 2,
                        "recovery_T": 1,
                    },
                ]
            },
            "external_control": [{"t": 3, "kind": "set_structure", "value": 2}],
        },
        has_uptake_channel=True,
        uptake_probe=_standard_uptake_probe(1),
    )


def external_redundant() -> Dict[str, Any]:
    model = endogenous_positive()
    model = {k: (dict(v) if isinstance(v, dict) else list(v) if isinstance(v, list) else v) for k, v in model.items()}
    model["id"] = "M_EXTERNAL_REDUNDANT"
    model["description"] = (
        "Positive endogenous homeostat plus a declared no-op external control event at t=0: "
        "external control present but not required (classification gap witness)."
    )
    sched = {k: (list(v) if isinstance(v, list) else v) for k, v in model["schedules"].items()}
    sched["external_control"] = [
        {"t": 0, "kind": "set_structure", "value": 2},
        {"t": 0, "kind": "set_memory", "value": "S"},
    ]
    model["schedules"] = sched
    return model


def relabeled_positive() -> Dict[str, Any]:
    """Positive model under a declared internal-memory label relabeling H<->S."""
    positive = endogenous_positive()
    swap = {"H": "S", "S": "H"}

    def renamed_fn(w: int, m: str, e: str) -> Tuple[int, str]:
        # Relabel inputs to the original transition and relabel the output back.
        orig_m = swap[m]
        w2, m2 = _positive_transition(w, orig_m, e)
        return (w2, swap[m2])

    model = _finite_model(
        "M_ENDO_POS_RELABELED",
        "Positive endogenous homeostat with internal memory labels relabeled H<->S (representation gauge witness).",
        renamed_fn,
        target_class={"kind": "structure_equals", "value": 2},
        initial_state=[2, "H"],
        schedules={
            "persist": _persist_schedule(8),
            "damage_trials": [
                {
                    "id": "drop_to_0_at_t2",
                    "time": 2,
                    "event": {"kind": "set_structure", "value": 0},
                    "env_sequence": ["nominal"] * 10,
                    "horizon": 10,
                    "recovery_T": 4,
                },
                {
                    "id": "drop_to_1_at_t2",
                    "time": 2,
                    "event": {"kind": "set_structure", "value": 1},
                    "env_sequence": ["nominal"] * 10,
                    "horizon": 10,
                    "recovery_T": 4,
                },
            ],
            "excess": _excess_schedule(8),
            "fluctuation": {"episodes": _standard_fluctuation_episodes()},
            "external_control": [],
        },
        has_uptake_channel=True,
        uptake_probe=_standard_uptake_probe(1),
    )
    return model


def all_models() -> Dict[str, Dict[str, Any]]:
    return {
        "endogenous_positive": endogenous_positive(),
        "persist_only_fixed": persist_only_fixed(),
        "structure_only": structure_only(),
        "no_sensor": no_sensor(),
        "overgrowth_susceptible": overgrowth_susceptible(),
        "slow_recovery": slow_recovery(),
        "fluct_no_overgrowth": fluct_no_overgrowth(),
        "exogenous_forced": exogenous_forced(),
        "external_restore": external_restore(),
        "external_redundant": external_redundant(),
        "relabeled_positive": relabeled_positive(),
    }


# ---------------------------------------------------------------------------
# CA gauge / intervention witness models
# ---------------------------------------------------------------------------


def ca_gauge_model() -> Dict[str, Any]:
    """Rule-170 ring with pure-shift background '01' and a two-cell moving defect."""
    # B_0 = '01010101'; flip cells 2 and 3 -> '01100101'.
    return {
        "id": "CA_RULE170_BG01_W8",
        "kind": "eca_ring",
        "description": "Exact Rule-170 ring N=8 with pure-shift background '01' (raw shift -1, p=2, L=2) and a 2-cell moving defect.",
        "rule": 170,
        "n": 8,
        "background": {"word": "01", "shift": -1, "phase": 0, "pure_shift": True},
        "initial_word": "01100101",
        "window": {"mode": "full"},
        "target_class": {"kind": "window_defect_count_equals", "value": 2},
        "gauge": {
            "translation": True,
            "temporal_origin": True,
            "temporal_origin_shift": 2,
            "background_phase": True,
            "reflection": False,
            "window_sensitivity": {"lo": 0, "hi": 2},
            "intervention_cells": [2, 3],
            "registry_absent": False,
        },
        "schedules": {"persist": {"env_sequence": ["nominal"] * 6, "horizon": 6}},
        "has_uptake_channel": False,
        "env_levels": dict(ENV_LEVELS),
        "nominal_env": "nominal",
    }


def ca_uptake_model() -> Dict[str, Any]:
    """Synthetic Rule-54 ring uptake probe where supply absorption depends on an internal marker."""
    # Rule 54, N=7: with internal marker off (0000000), flipping supply cell 2
    # makes test cell 1 equal 1 after one step; with internal marker on
    # (1000000), test cell 1 is already 1 after one step and the supply flip
    # makes no further difference.  Raw deltas: off none=0/nominal=1,
    # on none=1/nominal=1; response (delta minus none baseline): off=1, on=0.
    return {
        "id": "CA_RULE54_UPTAKE_W7",
        "kind": "eca_ring",
        "description": "Exact Rule-54 ring N=7 synthetic uptake probe: supply absorption at test cell 1 depends on an internal marker configuration.",
        "rule": 54,
        "n": 7,
        "background": {"word": "0", "shift": 0, "phase": 0, "pure_shift": True},
        "initial_word": "0000000",
        "window": {"mode": "interval", "lo": 0, "hi": 7},
        "target_class": {"kind": "window_defect_count_equals", "value": 0},
        "gauge": {"reflection": False, "registry_absent": False},
        "supply_actions": {
            "none": None,
            "nominal": {"kind": "flip_cells", "cells": [2]},
            "excess": {"kind": "flip_cells", "cells": [2]},
        },
        "uptake_probe": {
            "configurations": {
                "internal_marker_off": "0000000",
                "internal_marker_on": "1000000",
            },
            "supply_levels": ["none", "nominal"],
            "baseline_supply": "none",
            "steps": 1,
            "observable": {"kind": "cell_value", "cell": 1},
        },
        "has_uptake_channel": True,
        "env_levels": dict(ENV_LEVELS),
        "nominal_env": "nominal",
        "schedules": {"persist": {"env_sequence": ["nominal"] * 3, "horizon": 3}},
    }


# ---------------------------------------------------------------------------
# Headline implication ledger
# ---------------------------------------------------------------------------


def _entry(lhs: Sequence[str], rhs: Sequence[str], expected: bool) -> Dict[str, Any]:
    lhs_list = list(lhs)
    rhs_list = list(rhs)
    return {
        "lhs": lhs_list,
        "rhs": rhs_list,
        "expected": expected,
        "implication": f"{' and '.join(lhs_list)} => {' and '.join(rhs_list)}",
    }


HEADLINE_LEDGER: List[Dict[str, Any]] = [
    # Valid definitional implications.
    _entry(["MAINTAIN"], ["PERSIST"], True),
    _entry(["MAINTAIN"], ["REG_INTERNAL"], True),
    _entry(["MAINTAIN"], ["RESTORE"], True),
    _entry(["MAINTAIN"], ["OVERGROWTH_RESIST"], True),
    _entry(["MAINTAIN"], ["FLUCT_PERSIST"], True),
    _entry(["HOMEOSTATIC_REGULATION"], ["MAINTAIN"], True),
    _entry(["HOMEOSTATIC_REGULATION"], ["ENDOGENOUS"], True),
    _entry(["HOMEOSTATIC_REGULATION"], ["PERSIST"], True),
    _entry(["HOMEOSTATIC_REGULATION"], ["REG_INTERNAL"], True),
    _entry(["HOMEOSTATIC_REGULATION"], ["RESTORE"], True),
    _entry(["HOMEOSTATIC_REGULATION"], ["OVERGROWTH_RESIST"], True),
    _entry(["HOMEOSTATIC_REGULATION"], ["FLUCT_PERSIST"], True),
    _entry(["HOMEOSTATIC_REGULATION"], ["INTERNAL_FEEDBACK"], True),
    _entry(["ENDOGENOUS"], ["INTERNAL_FEEDBACK"], True),
    _entry(["ENDOGENOUS"], ["REG_INTERNAL"], True),
    _entry(["ENDOGENOUS"], ["not EXT_CONTROL_PRESENT"], True),
    _entry(["ENDOGENOUS"], ["not EXOGENOUS"], True),
    _entry(["EXOGENOUS"], ["EXT_CONTROL_PRESENT"], True),
    _entry(["EXOGENOUS"], ["EXT_CONTROL_REQUIRED"], True),
    _entry(["PERSIST_ONLY"], ["PERSIST"], True),
    _entry(["PERSIST_ONLY"], ["not REG_INTERNAL"], True),
    _entry(["PERSIST_ONLY"], ["not RESTORE"], True),
    _entry(["PERSIST_ONLY"], ["not OVERGROWTH_RESIST"], True),
    _entry(["PERSIST_ONLY"], ["not MAINTAIN"], True),
    _entry(["PERSIST_ONLY"], ["not ENDOGENOUS"], True),
    _entry(["PERSIST_ONLY"], ["not EXOGENOUS"], True),
    _entry(["MAINTAIN"], ["not EXOGENOUS"], True),
    # Invalid naive implications, each to be covered by a concrete model.
    _entry(["PERSIST"], ["RESTORE"], False),
    _entry(["PERSIST"], ["REG_INTERNAL"], False),
    _entry(["PERSIST"], ["MAINTAIN"], False),
    _entry(["PERSIST"], ["ENDOGENOUS"], False),
    _entry(["REG_INTERNAL"], ["RESTORE"], False),
    _entry(["REG_INTERNAL"], ["MAINTAIN"], False),
    _entry(["REG_INTERNAL"], ["OVERGROWTH_RESIST"], False),
    _entry(["REG_INTERNAL"], ["ENDOGENOUS"], False),
    _entry(["REG_INTERNAL"], ["INTERNAL_FEEDBACK"], False),
    _entry(["RESTORE"], ["MAINTAIN"], False),
    _entry(["RESTORE"], ["REG_INTERNAL"], False),
    _entry(["OVERGROWTH_RESIST"], ["FLUCT_PERSIST"], False),
    _entry(["OVERGROWTH_RESIST"], ["REG_INTERNAL"], False),
    _entry(["FLUCT_PERSIST"], ["REG_INTERNAL"], False),
    _entry(["FLUCT_PERSIST"], ["OVERGROWTH_RESIST"], False),
    _entry(["RESTORE", "OVERGROWTH_RESIST", "FLUCT_PERSIST", "PERSIST"], ["MAINTAIN"], False),
    _entry(["OVERGROWTH_RESIST", "FLUCT_PERSIST"], ["RESTORE"], False),
    _entry(["INTERNAL_FEEDBACK"], ["MAINTAIN"], False),
    _entry(["INTERNAL_FEEDBACK"], ["ENDOGENOUS"], False),
    _entry(["ENDOGENOUS"], ["MAINTAIN"], False),
    _entry(["ENDOGENOUS"], ["PERSIST"], False),
    _entry(["ENDOGENOUS"], ["RESTORE"], False),
    _entry(["ENDOGENOUS"], ["OVERGROWTH_RESIST"], False),
    _entry(["MAINTAIN"], ["INTERNAL_FEEDBACK"], False),
    _entry(["MAINTAIN"], ["ENDOGENOUS"], False),
    _entry(["MAINTAIN"], ["EXOGENOUS"], False),
    _entry(["EXOGENOUS"], ["MAINTAIN"], False),
    _entry(["EXOGENOUS"], ["RESTORE"], False),
    _entry(["EXOGENOUS"], ["not PERSIST"], False),
    _entry(["EXOGENOUS"], ["ENDOGENOUS"], False),
    _entry(["RESTORE", "OVERGROWTH_RESIST", "FLUCT_PERSIST"], ["MAINTAIN"], False),
    _entry(["PERSIST", "RESTORE", "OVERGROWTH_RESIST", "FLUCT_PERSIST"], ["ENDOGENOUS"], False),
]
