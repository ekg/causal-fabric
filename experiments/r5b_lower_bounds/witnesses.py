"""Named finite-mealy witnesses and exhaustive small-machine identity checks."""

from __future__ import annotations

from typing import Any, Hashable

from experiments.contextual_theory.model import MealyMachine, ceil_log2

from .core import (
    arbitrary_replacement_report,
    boolean_hierarchy_row,
    contextual_profile,
    direct_residual_row_counts,
    distinguishing_word,
    equality_matrix,
    index_matrix,
    obdd_width_profile,
    one_way_dcc_report,
    streaming_memory_report,
    two_way_protocol_bounds,
)


# ---------------------------------------------------------------------------
# Named Mealy machines
# ---------------------------------------------------------------------------

def equality_machine(n: int) -> MealyMachine:
    """n states, n input symbols, output 1 iff input symbol equals state."""
    states = tuple(range(n))
    inputs = tuple(range(n))
    outputs = (0, 1)
    return MealyMachine(
        name=f"EQ_{n}",
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition={(s, a): s for s in states for a in inputs},
        output={(s, a): 1 if s == a else 0 for s in states for a in inputs},
        initial=states,
    )


def index_machine(k: int) -> MealyMachine:
    """2^k states (k-bit strings), input coordinate j in 0..k-1, output bit_j."""
    states = tuple(range(1 << k))
    inputs = tuple(range(k))
    outputs = (0, 1)
    return MealyMachine(
        name=f"INDEX_{k}",
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition={(s, a): s for s in states for a in inputs},
        output={(s, a): (s >> a) & 1 for s in states for a in inputs},
        initial=states,
    )


def shift_register_machine(k: int) -> MealyMachine:
    """k-bit shift register initialised at 0; output is current state code.

    At each step output the current state then shift input bit into the low
    position (high bit dropped).  A singleton initial state gives an OBDD whose
    layer widths grow 1, 2, 4, ... and collapse to 1 at the terminal layer.
    """
    mask = (1 << k) - 1
    states = tuple(range(1 << k))
    inputs = (0, 1)
    outputs = states
    return MealyMachine(
        name=f"SHIFT_{k}",
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition={
            (s, a): ((s << 1) | a) & mask
            for s in states
            for a in inputs
        },
        output={(s, a): s for s in states for a in inputs},
        initial=(0,),
    )


# ---------------------------------------------------------------------------
# Exact open-loop witness report
# ---------------------------------------------------------------------------

def layer0_separator_certificate(machine: MealyMachine, horizon: int) -> dict[str, Any]:
    """Explicit shortest distinguishing word for every pair of layer-0 classes."""
    profile = contextual_profile(machine, horizon)
    representatives = [group[0] for group in profile["classes"][0]]
    separators = []
    for i, s1 in enumerate(representatives):
        for j in range(i + 1, len(representatives)):
            s2 = representatives[j]
            word = distinguishing_word(machine, s1, s2, horizon)
            separators.append(
                {
                    "class_a": i,
                    "class_b": j,
                    "state_a": s1,
                    "state_b": s2,
                    "word": list(word) if word is not None else None,
                    "verified": word is not None,
                }
            )
    return {
        "layer": 0,
        "class_count": len(representatives),
        "pair_count": len(separators),
        "all_separated": all(item["verified"] for item in separators),
        "separators": separators,
    }


def open_loop_witness_report(
    machine: MealyMachine,
    horizon: int,
    include_separators: bool = False,
) -> dict[str, Any]:
    profile = contextual_profile(machine, horizon)
    direct_counts = direct_residual_row_counts(machine, horizon)
    one_way = one_way_dcc_report(machine, horizon)
    arb = arbitrary_replacement_report(machine, horizon)
    obdd = obdd_width_profile(machine, horizon)
    streaming = streaming_memory_report(machine, horizon)
    report = {
        "name": machine.name,
        "states": len(machine.states),
        "inputs": len(machine.inputs),
        "outputs": len(machine.outputs),
        "initial_set_size": len(machine.initial),
        "horizon": horizon,
        "reachable_counts": profile["reachable_counts"],
        "class_counts": profile["class_counts"],
        "persistent_bits": profile["persistent_bits"],
        "transitions_well_defined": profile["transitions_well_defined"],
        "direct_distinct_row_counts": direct_counts,
        "direct_matches_profile": direct_counts == profile["class_counts"],
        "one_way_dcc": one_way,
        "arbitrary_replacement": arb,
        "obdd": {
            "width_profile": obdd["width_profile"],
            "width_bits": obdd["width_bits"],
            "matches_contextual": obdd["matches_contextual"],
            "well_defined": obdd["well_defined"],
            "layer_edge_counts": [len(layer) for layer in obdd["edges"]],
        },
        "streaming_memory": streaming,
        "identity_chain_ok": bool(
            direct_counts == profile["class_counts"]
            and one_way["matches_contextual"]
            and arb["counts_equal"]
            and arb["bits_equal"]
            and obdd["matches_contextual"]
            and obdd["well_defined"]
            and streaming["persistent_bits"] == profile["persistent_bits"]
            and profile["transitions_well_defined"]
        ),
    }
    if include_separators:
        report["layer0_separators"] = layer0_separator_certificate(machine, horizon)
    return report


def named_communication_witnesses() -> dict[str, Any]:
    equality = equality_machine(3)
    equality_report = open_loop_witness_report(
        equality, 1, include_separators=True
    )
    equality_report["matrix_hierarchy"] = boolean_hierarchy_row(
        equality_matrix(3), include_partition_witness=True
    )
    equality_report["protocol_bounds"] = two_way_protocol_bounds("equality", 3)

    indices = {}
    for k in (2, 3, 4):
        machine = index_machine(k)
        report = open_loop_witness_report(machine, 1)
        report["matrix_hierarchy"] = boolean_hierarchy_row(index_matrix(k))
        report["protocol_bounds"] = two_way_protocol_bounds("index", k)
        indices[f"index_{k}"] = report

    shift = open_loop_witness_report(shift_register_machine(2), 3)
    return {
        "equality_3": equality_report,
        "index_family": indices,
        "shift_register_2_horizon3": shift,
    }


# ---------------------------------------------------------------------------
# Exhaustive small Mealy identity scan
# ---------------------------------------------------------------------------

def _all_two_state_machines() -> list[MealyMachine]:
    machines: list[MealyMachine] = []
    states = (0, 1)
    inputs = (0, 1)
    outputs = (0, 1)
    edges = [(s, a) for s in states for a in inputs]
    for trans_code in range(1 << len(edges)):
        transition = {
            edge: (trans_code >> idx) & 1
            for idx, edge in enumerate(edges)
        }
        for out_code in range(1 << len(edges)):
            output = {
                edge: (out_code >> idx) & 1
                for idx, edge in enumerate(edges)
            }
            for initial in ((0,), (1,), (0, 1)):
                machines.append(
                    MealyMachine(
                        name=(
                            f"T2_t{trans_code}_o{out_code}_i{initial}"
                        ),
                        states=states,
                        inputs=inputs,
                        outputs=outputs,
                        transition=transition,
                        output=output,
                        initial=initial,
                    )
                )
    return machines


def _all_three_state_one_input_machines() -> list[MealyMachine]:
    machines: list[MealyMachine] = []
    states = (0, 1, 2)
    inputs = ("a",)
    outputs = (0, 1)
    for trans_code in range(3**3):
        digits = []
        code = trans_code
        for _ in range(3):
            digits.append(code % 3)
            code //= 3
        transition = {(s, "a"): digits[s] for s in states}
        for out_code in range(1 << 3):
            output = {(s, "a"): (out_code >> s) & 1 for s in states}
            machines.append(
                MealyMachine(
                    name=f"T3_t{trans_code}_o{out_code}",
                    states=states,
                    inputs=inputs,
                    outputs=outputs,
                    transition=transition,
                    output=output,
                    initial=states,
                )
            )
    return machines


def _identity_check_one(machine: MealyMachine, horizon: int) -> tuple[bool, str | None, dict[str, Any]]:
    profile = contextual_profile(machine, horizon)
    direct_counts = direct_residual_row_counts(machine, horizon)
    if direct_counts != profile["class_counts"]:
        return (
            False,
            f"{machine.name}: direct {direct_counts} != profile {profile['class_counts']}",
            {},
        )
    one_way = one_way_dcc_report(machine, horizon)
    if not one_way["matches_contextual"]:
        return False, f"{machine.name}: one-way mismatch", {}
    if any(
        item["bits"] != ceil_log2(item["distinct_rows"])
        if item["distinct_rows"] > 1
        else item["bits"] != 0
        for item in one_way["per_layer"]
    ):
        return False, f"{machine.name}: one-way bit formula", {}
    arb = arbitrary_replacement_report(machine, horizon)
    if not (arb["counts_equal"] and arb["bits_equal"]):
        return False, f"{machine.name}: arbitrary replacement mismatch", {}
    obdd = obdd_width_profile(machine, horizon)
    if not (obdd["matches_contextual"] and obdd["well_defined"]):
        return False, f"{machine.name}: OBDD mismatch", {}
    streaming = streaming_memory_report(machine, horizon)
    if streaming["persistent_bits"] != profile["persistent_bits"]:
        return False, f"{machine.name}: streaming mismatch", {}
    if not profile["transitions_well_defined"]:
        return False, f"{machine.name}: transitions not well defined", {}
    return True, None, profile


def exhaustive_small_mealy_identity_scan() -> dict[str, Any]:
    """Exhaustively verify the open-loop identity chain on small Mealy families.

    Family A: all 2-state, 2-input, 2-output Mealy machines over all 3
    nonempty initial subsets, horizon 2 (16*16*3 = 768 machines).

    Family B: all 3-state, 1-input, 2-output Mealy machines with initial set
    equal to all 3 states, horizon 3 (27*8 = 216 machines).
    """
    families = [
        {
            "name": "two_state_two_input_horizon2",
            "description": "all 2-state 2-input 2-output Mealy machines, "
            "all 3 nonempty initial subsets, horizon 2",
            "machines": _all_two_state_machines(),
            "horizon": 2,
        },
        {
            "name": "three_state_one_input_horizon3",
            "description": "all 3-state 1-input 2-output Mealy machines, "
            "initial set all states, horizon 3",
            "machines": _all_three_state_one_input_machines(),
            "horizon": 3,
        },
    ]
    family_results = []
    total_checks = 0
    total_failures = 0
    for family in families:
        failures = []
        checked = 0
        max_class_counts: dict[str, int] = {}
        for machine in family["machines"]:
            ok, message, profile = _identity_check_one(machine, family["horizon"])
            checked += 1
            if not ok:
                failures.append(message)
            else:
                key = str(profile["class_counts"])
                max_class_counts[key] = max_class_counts.get(key, 0) + 1
        total_checks += checked
        total_failures += len(failures)
        family_results.append(
            {
                "name": family["name"],
                "description": family["description"],
                "horizon": family["horizon"],
                "machine_count": len(family["machines"]),
                "checks": checked,
                "failures": failures,
                "failure_count": len(failures),
                "profile_histogram": dict(sorted(max_class_counts.items())),
            }
        )
    return {
        "total_checks": total_checks,
        "total_failures": total_failures,
        "families": family_results,
    }
