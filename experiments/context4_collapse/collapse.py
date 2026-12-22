"""Exact response-equality collapse analysis for finite deterministic transducers.

Definitions and proofs are in notes.md.  All computations here use exact finite
tables/integers (no floating point).
"""

from __future__ import annotations

import hashlib
import itertools
from typing import Any, Hashable, Mapping

from experiments.contextual_theory.model import (
    Environment,
    MealyMachine,
    ceil_log2,
    check_stationary_replacement,
    couple,
    layered_residual_realization,
    minimal_quotient_cost,
    minimize_mealy,
    replacement_coupled_state_counts,
    validate_environment,
    validate_machine,
)


# ---------------------------------------------------------------------------
# Canonical exact response keys
# ---------------------------------------------------------------------------

def canonical_symbol(x: Hashable) -> tuple[str, str]:
    """Total, comparable, deterministic encoding of an output/input symbol."""
    return (type(x).__name__, str(x))


def response_tree_key(
    machine: MealyMachine,
    state: Hashable,
    horizon: int,
    memo: dict[tuple[Hashable, int], Any] | None = None,
) -> Any:
    """Exact rooted response tree for all input words of length <= horizon.

    Inputs are encoded by their position in machine.inputs (shared alphabet
    order across compared machines); outputs use canonical_symbol.
    """
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    if memo is None:
        memo = {}
    key = (state, horizon)
    if key in memo:
        return memo[key]
    if horizon == 0:
        sig: Any = ()
    else:
        sig = tuple(
            (
                idx,
                canonical_symbol(machine.output[(state, i)]),
                response_tree_key(
                    machine,
                    machine.transition[(state, i)],
                    horizon - 1,
                    memo,
                ),
            )
            for idx, i in enumerate(machine.inputs)
        )
    memo[key] = sig
    return sig


def canonical_rooted_machine_key(machine: MealyMachine, root: Hashable) -> Any:
    """Canonical form of a rooted deterministic Mealy machine up to isomorphism.

    Assumes all states of `machine` are reachable from `root` (as produced by
    minimize_mealy(..., initial=(state,), restrict_reachable=True)).  Exact brute
    force over state relabelings, guarded to small machines.
    """
    states = tuple(machine.states)
    n = len(states)
    if n > 6:
        raise ValueError("canonical_rooted_machine_key brute force guard: >6 states")
    index = {s: k for k, s in enumerate(states)}
    root_idx = index[root]
    out_enc = {
        (k, idx): canonical_symbol(machine.output[(s, i)])
        for k, s in enumerate(states)
        for idx, i in enumerate(machine.inputs)
    }
    next_idx = {
        (k, idx): index[machine.transition[(s, i)]]
        for k, s in enumerate(states)
        for idx, i in enumerate(machine.inputs)
    }
    best: Any = None
    for perm in itertools.permutations(range(n)):
        # perm maps old state index -> new canonical label
        enc = []
        for old in range(n):
            edges = tuple(
                (idx, out_enc[(old, idx)], perm[next_idx[(old, idx)]])
                for idx in range(len(machine.inputs))
            )
            enc.append((perm[old], edges))
        enc.sort(key=lambda item: item[0])
        candidate = (perm[root_idx], tuple(enc))
        if best is None or candidate < best:
            best = candidate
    return best


def rooted_behavior_key(machine: MealyMachine, state: Hashable) -> Any:
    """Exact infinite-horizon response key of a single rooted state."""
    minim = minimize_mealy(machine, initial=(state,), restrict_reachable=True)
    root = minim.class_of[state]
    return canonical_rooted_machine_key(minim.quotient, root)


def response_profile(
    region: MealyMachine,
    env: Environment,
    horizon: int | None,
) -> dict[str, Any]:
    """E-restricted response profile of a region.

    For each declared initial region state s0, form the tuple over declared
    initial environment states q0 in env.initial order of the rooted external
    response of product state (s0, q0) (finite horizon tree, or infinite
    canonical rooted machine key).  The profile *set* is the set of these
    tuples: duplicates (several initial region states with identical vectors)
    do not change the set of feasible intrinsic replacements.
    """
    validate_machine(region)
    validate_environment(env)
    product = couple(region, env)
    indexed: dict[Hashable, Any] = {}
    memo: dict[tuple[Hashable, int], Any] = {}
    for s0 in region.initial:
        vec = []
        for q0 in env.initial:
            x = (s0, q0)
            if horizon is None:
                vec.append(rooted_behavior_key(product, x))
            else:
                vec.append(response_tree_key(product, x, horizon, memo))
        indexed[s0] = tuple(vec)
    return {
        "indexed": indexed,
        "set": frozenset(indexed.values()),
    }


def profile_summary(profile: Mapping[str, Any]) -> dict[str, Any]:
    """Deterministic JSON-friendly summary of a response profile."""
    vectors = sorted(repr(v) for v in profile["set"])
    digest = hashlib.sha256(repr(vectors).encode("utf-8")).hexdigest()
    return {
        "profile_set_size": len(profile["set"]),
        "profile_indexed_size": len(profile["indexed"]),
        "profile_sha256": digest,
    }


def profiles_equal(p1: Mapping[str, Any], p2: Mapping[str, Any]) -> bool:
    return p1["set"] == p2["set"]


# ---------------------------------------------------------------------------
# Exact costs in singleton environments
# ---------------------------------------------------------------------------

def singleton_environment_check(env: Environment) -> None:
    if len(env.states) != 1 or tuple(env.initial) != (env.states[0],):
        raise ValueError("exact singleton formula requires |Q|=1 and initial=(q0,)")


def exact_min_cost_singleton(
    region: MealyMachine,
    env: Environment,
    horizon: int | None = None,
) -> dict[str, Any]:
    """Exact minimum arbitrary-replacement cost when |Q|=1.

    Round 3 Theorem 4: with a singleton environment, minimizing the coupled
    product (finite-horizon layered residual classes or stationary Mealy
    quotient) yields the minimum replacement state counts over all
    deterministic replacements with the same interface.
    """
    singleton_environment_check(env)
    product = couple(region, env)
    if horizon is None:
        minim = minimize_mealy(product, initial=product.initial, restrict_reachable=True)
        return {
            "mode": "stationary",
            "states": minim.state_count,
            "bits": minim.bits,
            "table_states": minim.state_count,
        }
    trans, layer_classes, init_map = layered_residual_realization(product, horizon)
    counts = [len(layer_classes[t]) for t in range(horizon + 1)]
    max_count = max(counts) if counts else 0
    bits = ceil_log2(max_count) if max_count > 1 else 0
    return {
        "mode": f"layered_T{horizon}",
        "layer_counts": counts,
        "max_layer_states": max_count,
        "bits": bits,
        "table_states": sum(counts),
    }


# ---------------------------------------------------------------------------
# Bounded exact exhaustive search over stationary replacement tables
# ---------------------------------------------------------------------------

def _hash_signatures(signatures: frozenset[Any]) -> str:
    lines = sorted(repr(sig) for sig in signatures)
    return hashlib.sha256(repr(lines).encode("utf-8")).hexdigest()


def bounded_stationary_replacement_search(
    region: MealyMachine,
    env: Environment,
    max_states: int = 2,
) -> dict[str, Any]:
    """Exhaustively enumerate deterministic replacement tables up to max_states.

    Intended only for tiny alphabets/state bounds.  A table is feasible iff
    some initial map from region.initial into its states makes it valid in E
    for all finite external words (check_stationary_replacement).  For each
    feasible table we record the minimum coupled-reachable replacement state
    count over valid initial maps.  Feasible *table* sets depend only on the
    E-response profile; this function lets tests verify that directly.
    """
    validate_machine(region)
    validate_environment(env)
    inputs = region.inputs
    outputs = region.outputs
    s0_list = tuple(region.initial)
    feasible_sigs: set[tuple[int, tuple[int, ...], tuple[Hashable, ...]]] = set()
    per_state_count: dict[int, dict[str, Any]] = {}
    global_best_states: int | None = None
    global_best_bits: int | None = None
    global_best_example: dict[str, Any] | None = None

    for n in range(1, max_states + 1):
        cell_list = [(s, a) for s in range(n) for a in inputs]
        table_count = 0
        feasible_count = 0
        min_table_states: int | None = None
        min_table_bits: int | None = None
        next_choices = list(itertools.product(range(n), repeat=len(cell_list)))
        out_choices = list(itertools.product(outputs, repeat=len(cell_list)))
        assignments = list(itertools.product(range(n), repeat=len(s0_list)))
        for next_vals in next_choices:
            trans = {cell_list[k]: next_vals[k] for k in range(len(cell_list))}
            for out_vals in out_choices:
                table_count += 1
                outs = {cell_list[k]: out_vals[k] for k in range(len(cell_list))}
                valid_table = False
                table_best_states: int | None = None
                table_best_bits: int | None = None
                table_best_assignment: tuple[int, ...] | None = None
                for assign in assignments:
                    initial_map = dict(zip(s0_list, assign))
                    init_states = tuple(sorted(set(assign)))
                    candidate = MealyMachine(
                        name=f"bounded_{n}",
                        states=tuple(range(n)),
                        inputs=inputs,
                        outputs=outputs,
                        transition=trans,
                        output=outs,
                        initial=init_states,
                    )
                    ok, _ = check_stationary_replacement(
                        region, env, candidate, initial_map, horizon=None
                    )
                    if not ok:
                        continue
                    counts = replacement_coupled_state_counts(
                        region, env, candidate, initial_map
                    )
                    states_n = counts["replacement_states_reachable"]
                    bits_n = counts["persistent_bits"]
                    valid_table = True
                    if (
                        table_best_states is None
                        or states_n < table_best_states
                        or (states_n == table_best_states and bits_n < int(table_best_bits))
                    ):
                        table_best_states = states_n
                        table_best_bits = bits_n
                        table_best_assignment = assign
                if valid_table:
                    feasible_count += 1
                    assert table_best_states is not None and table_best_bits is not None
                    feasible_sigs.add((n, tuple(next_vals), tuple(repr(o) for o in out_vals)))
                    if min_table_states is None or table_best_states < min_table_states:
                        min_table_states = table_best_states
                        min_table_bits = table_best_bits
                    if (
                        global_best_states is None
                        or table_best_states < global_best_states
                        or (
                            table_best_states == global_best_states
                            and table_best_bits < int(global_best_bits)
                        )
                    ):
                        global_best_states = table_best_states
                        global_best_bits = table_best_bits
                        global_best_example = {
                            "n": n,
                            "next": next_vals,
                            "out": tuple(repr(o) for o in out_vals),
                            "assignment": table_best_assignment,
                        }
        per_state_count[n] = {
            "tables_checked": table_count,
            "feasible_tables": feasible_count,
            "min_reachable_states": min_table_states,
            "min_persistent_bits": min_table_bits,
        }

    return {
        "max_states_searched": max_states,
        "per_state_table_count": per_state_count,
        "feasible_table_signatures": frozenset(feasible_sigs),
        "feasible_table_count": len(feasible_sigs),
        "feasible_signature_sha256": _hash_signatures(frozenset(feasible_sigs)),
        "min_reachable_states": global_best_states,
        "min_persistent_bits": global_best_bits,
        "min_example": global_best_example,
    }


def bounded_search_summary(search: Mapping[str, Any]) -> dict[str, Any]:
    """JSON-friendly view of bounded_stationary_replacement_search output."""
    return {
        "max_states_searched": search["max_states_searched"],
        "per_state_table_count": search["per_state_table_count"],
        "feasible_table_count": search["feasible_table_count"],
        "feasible_signature_sha256": search["feasible_signature_sha256"],
        "min_reachable_states": search["min_reachable_states"],
        "min_persistent_bits": search["min_persistent_bits"],
        "min_example": search["min_example"],
    }


# ---------------------------------------------------------------------------
# Serialization helpers
# ---------------------------------------------------------------------------

def machine_to_dict(machine: MealyMachine) -> dict[str, Any]:
    def pairs(mapping: Mapping[tuple[Hashable, Hashable], Hashable]) -> list[list[Any]]:
        return [
            [repr(s), repr(a), repr(mapping[(s, a)])]
            for s in machine.states
            for a in machine.inputs
        ]

    return {
        "name": machine.name,
        "states": [repr(s) for s in machine.states],
        "inputs": [repr(a) for a in machine.inputs],
        "outputs": [repr(b) for b in machine.outputs],
        "initial": [repr(s) for s in machine.initial],
        "transition": pairs(machine.transition),
        "output": pairs(machine.output),
    }


def environment_to_dict(env: Environment) -> dict[str, Any]:
    return {
        "name": env.name,
        "states": [repr(q) for q in env.states],
        "external_inputs": [repr(i) for i in env.external_inputs],
        "external_outputs": [repr(o) for o in env.external_outputs],
        "interface_inputs": [repr(a) for a in env.interface_inputs],
        "interface_outputs": [repr(b) for b in env.interface_outputs],
        "initial": [repr(q) for q in env.initial],
        "interface_output": [
            [repr(q), repr(i), repr(env.interface_output[(q, i)])]
            for q in env.states
            for i in env.external_inputs
        ],
        "transition": [
            [repr(q), repr(i), repr(b), repr(env.transition[(q, i, b)])]
            for q in env.states
            for i in env.external_inputs
            for b in env.interface_outputs
        ],
        "observation": [
            [repr(q), repr(i), repr(b), repr(env.observation[(q, i, b)])]
            for q in env.states
            for i in env.external_inputs
            for b in env.interface_outputs
        ],
    }


def quotient_cost_summary(region: MealyMachine, env: Environment) -> dict[str, Any]:
    cost = minimal_quotient_cost(region, env, horizon=None)
    return {
        "quotient_count": cost["quotient_count"],
        "valid_count": cost["valid_count"],
        "min_reachable_states": cost["min_reachable_states"],
        "min_bits": cost["min_bits"],
        "best_partitions": [list(p) for p in cost["best_partitions"]],
    }
