"""Operational homeostatic-benchmark coordinates, labels, and cost vectors.

All labels are declared boolean combinations of exact coordinate flags; no
combined scalar score or vague ranking is produced.  Cost coordinates are
always reported separately.
"""

from __future__ import annotations

import json
import math
from typing import Dict, List, Mapping, Sequence

COST_VECTOR_KEYS: Tuple[str, ...] = (
    "cell_steps",
    "fsm_state_updates",
    "trajectories_checked",
    "configurations_checked",
    "uptake_experiments",
    "restoration_experiments",
    "overgrowth_experiments",
    "fluctuation_experiments",
    "internal_state_labels",
    "readout_bits",
    "action_alphabet_size",
    "actuator_bits",
    "memory_bits",
    "controller_table_entries",
    "interface_alphabet_size",
    "interface_bits_per_step",
    "environment_bits_per_step",
    "interface_schedule_bits",
    "clock_bits",
    "encoder_bits",
    "row_bits",
    "canonical_hash_bits",
    "record_json_bytes",
)

# Exact coordinate flags used by ``classify_coordinates``.
COORDINATE_FLAGS: Tuple[str, ...] = (
    "unresolved_cap",
    "target_is_background",
    "persistence",
    "dynamics_implemented_response",
    "rule_consistent",
    "external_script_override",
    "internal_state_conditioned_uptake",
    "restoration",
    "overgrowth_resistance",
    "fluctuation_persistence",
    "minimal_condition_satisfied",
)

CLASSIFICATION_LABELS: Tuple[str, ...] = (
    "unresolved_cap",
    "vacuous_background_target",
    "non_persistent",
    "exogenous_scripted",
    "persistence_only",
    "partial_response",
    "dynamics_implemented_repair_no_overgrowth_resistance",
    "endogenous_homeostatic",
)


def bits_for(count: int) -> int:
    """Exact fixed-width bits to encode one of ``count`` symbols (0 if <=1)."""
    if count <= 1:
        return 0
    return (count - 1).bit_length()


def make_cost_vector(**overrides) -> Dict[str, int]:
    out = {key: 0 for key in COST_VECTOR_KEYS}
    out["canonical_hash_bits"] = 256
    for key, value in overrides.items():
        if key not in out:
            raise KeyError("unknown cost-vector key %s" % key)
        out[key] = int(value)
    return out


def canonical_record_bytes(record: Mapping[str, object]) -> int:
    """Exact UTF-8 bytes of the canonical JSON serialization of a record."""
    return len(json.dumps(record, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def classify_coordinates(coords: Mapping[str, bool]) -> str:
    """Declared boolean precedence; not a score and not a biological claim."""
    if coords.get("unresolved_cap", False):
        return "unresolved_cap"
    if coords.get("target_is_background", False):
        return "vacuous_background_target"
    if not coords.get("persistence", False):
        return "non_persistent"
    if coords.get("external_script_override", False) or not coords.get(
        "rule_consistent", False
    ):
        return "exogenous_scripted"
    if not coords.get("dynamics_implemented_response", False):
        return "persistence_only"
    all_core = (
        coords.get("internal_state_conditioned_uptake", False)
        and coords.get("restoration", False)
        and coords.get("overgrowth_resistance", False)
        and coords.get("fluctuation_persistence", False)
        and coords.get("minimal_condition_satisfied", False)
    )
    if all_core:
        return "endogenous_homeostatic"
    if coords.get("restoration", False) and coords.get(
        "internal_state_conditioned_uptake", False
    ):
        return "dynamics_implemented_repair_no_overgrowth_resistance"
    return "partial_response"


def readout_sufficiency(
    states: Sequence[str],
    outcomes: Sequence[bool],
    readouts: Mapping[str, Sequence[object]],
    max_witnesses: int = 8,
) -> Dict[str, object]:
    """Exact finite check whether outcome is a function of a declared readout.

    A readout is *sufficient* iff every fiber (equal readout value) has a
    single outcome value.  Alias pairs are unordered pairs of states with the
    same readout value and different outcomes; the exact count and a bounded
    sorted witness list are reported.
    """
    assert len(states) == len(outcomes)
    out: Dict[str, object] = {}
    for name in sorted(readouts):
        values = list(readouts[name])
        assert len(values) == len(states)
        fibers: Dict[object, List[int]] = {}
        for idx, val in enumerate(values):
            key = val
            fibers.setdefault(key, []).append(idx)
        alias_pairs = 0
        witnesses: List[List[str]] = []
        for key in sorted(fibers, key=lambda z: str(z)):
            idxs = fibers[key]
            pos = [i for i in idxs if outcomes[i]]
            neg = [i for i in idxs if not outcomes[i]]
            alias_pairs += len(pos) * len(neg)
            if pos and neg and len(witnesses) < max_witnesses:
                witnesses.append([states[pos[0]], states[neg[0]]])
        out[name] = {
            "distinct_values": len(fibers),
            "bits": bits_for(len(fibers)),
            "sufficient": alias_pairs == 0,
            "alias_pair_count": alias_pairs,
            "alias_witnesses": witnesses,
        }
    return out


def requisite_variety_check(
    disturbance_states: Sequence[str],
    required_response: Mapping[str, str],
    response_alphabet: Sequence[str],
) -> Dict[str, object]:
    """Exact finite requisite-variety bookkeeping.

    ``required_response[d]`` is the declared response needed for disturbance
    class ``d``.  The check reports the number of disturbances, the number of
    distinct required responses, the declared response alphabet size, and
    whether the alphabet contains every required response.
    """
    needed = sorted(set(required_response[d] for d in disturbance_states))
    missing = [r for r in needed if r not in set(response_alphabet)]
    return {
        "disturbance_count": len(disturbance_states),
        "required_response_count": len(needed),
        "required_responses": needed,
        "response_alphabet_size": len(response_alphabet),
        "response_alphabet": list(response_alphabet),
        "sufficient_alphabet": len(missing) == 0,
        "missing_responses": missing,
        "disturbance_bits": bits_for(len(disturbance_states)),
        "response_bits": bits_for(len(needed)),
    }


def schedule_bits(
    events: Sequence[Mapping[str, object]],
    horizon: int,
    action_alphabet_size: int,
    param_bits: int,
) -> int:
    """Declared sparse encoding bits for an external event schedule.

    Each event is encoded as (time, action, parameter) with
    ``ceil(log2(horizon+1)) + ceil(log2(action_alphabet_size)) + param_bits``
    bits; an empty schedule costs 0 bits.  The declared encoding is
    fixed-width per event and does not claim compression optimality.
    """
    if not events:
        return 0
    time_bits = bits_for(horizon + 1)
    action_bits = bits_for(action_alphabet_size)
    return len(events) * (time_bits + action_bits + param_bits)
