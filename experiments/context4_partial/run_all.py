"""Regenerate lane-2 results.json and run internal consistency checks."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .semantics import (
    DC,
    UNDEF,
    DontCareSpec,
    MealyMachine,
    PartialObservationContext,
    PartialTransitionMachine,
    _Marker,
)
from .witnesses import (
    exhaustive_closed_cover_checks,
    hardness_family_checks,
    nonunique_minimum_example,
    sanity_limits,
    three_state_context,
    three_state_direct_spec,
    three_state_region,
    two_state_hidden_output_fixture,
    two_state_input_restriction_fixture,
    undefined_vs_dontcare_examples,
    witness_3state,
)


def _key(value: Any) -> str:
    if isinstance(value, _Marker):
        return value.name
    if isinstance(value, tuple):
        return repr(value)
    return str(value)


def jsonable(obj: Any) -> Any:
    if isinstance(obj, _Marker):
        return obj.name
    if isinstance(obj, dict):
        return {_key(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, MealyMachine):
        return {
            "name": obj.name,
            "states": jsonable(obj.states),
            "inputs": jsonable(obj.inputs),
            "outputs": jsonable(obj.outputs),
            "transition": {repr(k): jsonable(v) for k, v in obj.transition.items()},
            "output": {repr(k): jsonable(v) for k, v in obj.output.items()},
            "initial": jsonable(obj.initial),
        }
    if isinstance(obj, PartialObservationContext):
        return {
            "name": obj.name,
            "allowed_inputs": jsonable(obj.allowed_inputs),
            "observation_map": {repr(k): jsonable(v) for k, v in obj.observation_map.items()},
        }
    if isinstance(obj, DontCareSpec):
        return {
            "name": obj.name,
            "states": jsonable(obj.states),
            "inputs": jsonable(obj.inputs),
            "outputs": jsonable(obj.outputs),
            "transition": {repr(k): jsonable(v) for k, v in obj.transition.items()},
            "output": {repr(k): jsonable(v) for k, v in obj.output.items()},
            "initial": jsonable(obj.initial),
        }
    if isinstance(obj, PartialTransitionMachine):
        return {
            "name": obj.name,
            "states": jsonable(obj.states),
            "inputs": jsonable(obj.inputs),
            "outputs": jsonable(obj.outputs),
            "transition": {repr(k): jsonable(v) for k, v in obj.transition.items()},
            "output": {repr(k): jsonable(v) for k, v in obj.output.items()},
            "initial": jsonable(obj.initial),
        }
    if isinstance(obj, (set, frozenset)):
        return sorted(jsonable(v) for v in obj)
    if isinstance(obj, (int, float, bool, str)) or obj is None:
        return obj
    return repr(obj)


def build_results() -> dict[str, Any]:
    w3 = witness_3state()
    results = {
        "lane": "round4-lane2-partial-observation-dont-care",
        "model": {
            "region": "total finite deterministic Mealy machine",
            "context": "one-state open-loop partial-observation context (allowed_inputs, observation_map, unbounded horizon)",
            "don't_care": "DC = free wildcard output/transition; no constraint at or beyond that entry",
            "undefined": "UNDEF = observable abort; run stops; exact domain+output equivalence, not wildcard",
            "replacement_classes": [
                "arbitrary total deterministic Mealy replacement (minimum = minimum closed cover)",
                "partition quotient of the induced don't-care spec",
                "full-interface Mealy congruence quotient of R (Round-3 quotient-of-R class)",
            ],
            "cost": "reachable replacement states in coupled product; persistent bits = ceil(log2(states))",
        },
        "witness_3state": w3,
        "witness_2state_hidden_output": two_state_hidden_output_fixture(),
        "witness_2state_input_restriction": two_state_input_restriction_fixture(),
        "nonunique_minimum": nonunique_minimum_example(),
        "undefined_vs_dontcare": undefined_vs_dontcare_examples(),
        "hardness_family": hardness_family_checks(),
        "exhaustive_closed_cover_checks": exhaustive_closed_cover_checks(),
        "sanity_limits": sanity_limits(),
    }
    return results


def main() -> None:
    results = build_results()
    out = Path(__file__).resolve().parent / "results.json"
    out.write_text(json.dumps(jsonable(results), indent=2, sort_keys=True))
    print(f"wrote {out}")
    # Internal assertions for the headline finite claims.
    w3 = results["witness_3state"]
    assert w3["strict_cover_beats_partition"]
    assert w3["min_closed_cover"]["min_states"] == 2
    assert w3["min_partition_quotient"]["min_states"] == 3
    assert w3["min_quotient_of_region"]["min_reachable_states"] == 3
    assert w3["context_replacement"]["ok"]
    assert w3["bruteforce_context_raw"]["min_states"] == 2
    assert results["undefined_vs_dontcare"]["distinction_holds"]
    assert results["hardness_family"]["total_mismatches"] == 0
    assert results["exhaustive_closed_cover_checks"]["n3_totalT"][
        "cover_bruteforce_min_mismatches"
    ] == 0
    assert results["sanity_limits"]["full_observation"]["failures"] == 0
    assert results["sanity_limits"]["empty_observation"]["failures"] == 0
    print("internal assertions passed")


if __name__ == "__main__":
    main()
