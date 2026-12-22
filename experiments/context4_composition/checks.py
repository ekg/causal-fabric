"""Exact finite checks for Round-4 lane 6.

These are certificates on declared finite domains, not proofs; the proofs are
in ``notes.md``.  All checks use exact deterministic transitions/tables.
"""

from __future__ import annotations

import random
from itertools import product
from typing import Any, Dict, List, Tuple

from experiments.contextual_composition.machines import (
    Environment,
    Mealy,
    cascade_product,
    contextual_cost,
    full_induced_env_for_r1,
    full_induced_env_for_r2,
    parallel_product,
    product_environment_typed,
)
from experiments.contextual_composition.witnesses import (
    all_two_state_binary_mealy,
    fully_distinguishing_env,
)

from .core import (
    behavior_equal,
    closure_machine,
    delayed_controller,
    env_behavior_equal,
    feedback_well_defined,
    minimal_arbitrary_cost_small,
    possible_trace_family,
    rectangular_trimmed_cascade_envs,
)
from .witnesses import (
    algebraic_identity_controller,
    algebraic_negation_controller,
    delayed_negation_controller,
    minimal_feedback_env,
    minimal_feedback_env_raw_observation,
)


def behavior_equal_pairs(machines: List[Mealy]) -> List[Tuple[int, int]]:
    pairs: List[Tuple[int, int]] = []
    for i in range(len(machines)):
        for j in range(i + 1, len(machines)):
            if behavior_equal(machines[i], machines[j]):
                pairs.append((i, j))
    return pairs


def _random_env(rng: random.Random, nq: int = 2, ext_inputs=(0, 1)) -> Environment:
    states = tuple(range(nq))
    outputs = (0, 1)
    omega = {(q, u): rng.choice((0, 1)) for q in states for u in ext_inputs}
    eta = {
        (q, u, y): rng.randrange(nq)
        for q in states
        for u in ext_inputs
        for y in outputs
    }
    zeta = {
        (q, u, y): rng.choice((0, 1, 2))
        for q in states
        for u in ext_inputs
        for y in outputs
    }
    return Environment(
        states=states,
        initial=(0,),
        ext_inputs=tuple(ext_inputs),
        omega=omega,
        eta=eta,
        zeta=zeta,
    )


def preservation_checks() -> Dict[str, Any]:
    """Exhaustive over all full-behavior-equal pairs of 2-state binary machines."""
    machines = all_two_state_binary_mealy()
    pairs = behavior_equal_pairs(machines)
    context_machines = [machines[0], machines[42], machines[77], machines[136]]

    parallel_checks = 0
    parallel_failures = 0
    cascade_checks = 0
    cascade_failures = 0
    for i, j in pairs:
        m1, m2 = machines[i], machines[j]
        for s in context_machines:
            parallel_checks += 1
            if not behavior_equal(parallel_product(m1, s), parallel_product(m2, s)):
                parallel_failures += 1
            parallel_checks += 1
            if not behavior_equal(parallel_product(s, m1), parallel_product(s, m2)):
                parallel_failures += 1
            cascade_checks += 1
            if not behavior_equal(cascade_product(m1, s), cascade_product(m2, s)):
                cascade_failures += 1
            cascade_checks += 1
            if not behavior_equal(cascade_product(s, m1), cascade_product(s, m2)):
                cascade_failures += 1

    rng = random.Random(20250306)
    delayed_envs = [
        minimal_feedback_env(),
        minimal_feedback_env_raw_observation(),
        fully_distinguishing_env((0, 1), (0, 1)),
        _random_env(rng, nq=2),
    ]
    delayed_checks = 0
    delayed_failures = 0
    quotient_cost_checks = 0
    quotient_cost_failures = 0
    for i, j in pairs:
        m1, m2 = machines[i], machines[j]
        for env in delayed_envs:
            delayed_checks += 1
            if not env_behavior_equal(m1, m2, env):
                delayed_failures += 1
            quotient_cost_checks += 1
            if contextual_cost(m1, env) != contextual_cost(m2, env):
                quotient_cost_failures += 1

    # Unique zero-delay/delayed feedback closure preservation (where defined).
    unique_controllers = [
        algebraic_identity_controller(),
        algebraic_negation_controller(),
        delayed_controller(minimal_feedback_env(), (0, 1)),
        delayed_negation_controller(),
    ]
    unique_checks = 0
    unique_failures = 0
    unique_defined_pairs = 0
    for i, j in pairs:
        m1, m2 = machines[i], machines[j]
        for ctrl in unique_controllers:
            unique_checks += 1
            if feedback_well_defined(m1, ctrl) and feedback_well_defined(m2, ctrl):
                unique_defined_pairs += 1
                for q0 in ctrl.initial:
                    c1 = closure_machine(m1, ctrl, q0)
                    c2 = closure_machine(m2, ctrl, q0)
                    if not behavior_equal(c1, c2):
                        unique_failures += 1

    # Relational preservation without uniqueness: set-valued trace families.
    ambiguous_controllers = [
        algebraic_identity_controller(),
        algebraic_negation_controller(),
        delayed_negation_controller(),
        delayed_controller(minimal_feedback_env(), (0, 1)),
    ]
    relational_checks = 0
    relational_failures = 0
    for i, j in pairs:
        m1, m2 = machines[i], machines[j]
        for ctrl in ambiguous_controllers:
            relational_checks += 1
            for q0 in ctrl.initial:
                f1 = possible_trace_family(m1, ctrl, q0, 2)
                f2 = possible_trace_family(m2, ctrl, q0, 2)
                if f1 != f2:
                    relational_failures += 1
                    break

    return {
        "behavior_equal_pairs_exhaustive": len(pairs),
        "parallel_checks": parallel_checks,
        "parallel_failures": parallel_failures,
        "cascade_checks": cascade_checks,
        "cascade_failures": cascade_failures,
        "delayed_feedback_checks": delayed_checks,
        "delayed_feedback_failures": delayed_failures,
        "quotient_cost_checks": quotient_cost_checks,
        "quotient_cost_failures": quotient_cost_failures,
        "unique_feedback_closure_checks": unique_checks,
        "unique_feedback_defined_pair_checks": unique_defined_pairs,
        "unique_feedback_closure_failures": unique_failures,
        "relational_trace_family_checks": relational_checks,
        "relational_trace_family_failures": relational_failures,
    }


def cost_invariance_check(n_envs: int = 8) -> Dict[str, Any]:
    """Behavior-equal 2-state regions have equal C_arb and C_quot in every env."""
    machines = all_two_state_binary_mealy()
    pairs = behavior_equal_pairs(machines)
    rng = random.Random(1618033)
    envs = [_random_env(rng, nq=rng.choice((1, 2)), ext_inputs=(0, 1)) for _ in range(n_envs)]
    quotient_checks = 0
    quotient_mismatches = 0
    arbitrary_checks = 0
    arbitrary_mismatches = 0
    behavior_checks = 0
    behavior_failures = 0
    for env in envs:
        costs = [contextual_cost(m, env) for m in machines]
        arb = [minimal_arbitrary_cost_small(m, env) for m in machines]
        for i, j in pairs:
            behavior_checks += 1
            if not env_behavior_equal(machines[i], machines[j], env):
                behavior_failures += 1
            quotient_checks += 1
            if costs[i] != costs[j]:
                quotient_mismatches += 1
            arbitrary_checks += 1
            if arb[i] != arb[j]:
                arbitrary_mismatches += 1
    return {
        "machines_checked": len(machines),
        "behavior_equal_pairs": len(pairs),
        "environments_checked": n_envs,
        "environment_restricted_behavior_checks": behavior_checks,
        "environment_restricted_behavior_failures": behavior_failures,
        "quotient_cost_checks": quotient_checks,
        "quotient_cost_mismatches": quotient_mismatches,
        "arbitrary_cost_checks": arbitrary_checks,
        "arbitrary_cost_mismatches": arbitrary_mismatches,
    }


def rectangular_trim_bound_check(trials: int = 300) -> Dict[str, Any]:
    """Random finite check of the rectangular trimmed cascade product bound."""
    rng = random.Random(3141592)
    machines = all_two_state_binary_mealy()
    checks = 0
    failures = 0
    strict = 0
    full_checks = 0
    full_failures = 0
    rect_strictly_cheaper_than_full = 0
    for _ in range(trials):
        r1 = rng.choice(machines)
        r2 = rng.choice(machines)
        env = _random_env(rng, nq=rng.choice((1, 2)), ext_inputs=(0, 1))
        comp = cascade_product(r1, r2)
        e1, e2 = rectangular_trimmed_cascade_envs(env, r1, r2)
        c_comp = contextual_cost(comp, env)[0]
        c1 = contextual_cost(r1, e1)[0]
        c2 = contextual_cost(r2, e2)[0]
        checks += 1
        if c_comp > c1 * c2:
            failures += 1
        elif c_comp < c1 * c2:
            strict += 1
        f1 = full_induced_env_for_r1(env, r1, r2)
        f2 = full_induced_env_for_r2(env, r1, r2)
        cf1 = contextual_cost(r1, f1)[0]
        cf2 = contextual_cost(r2, f2)[0]
        full_checks += 1
        if c_comp > cf1 * cf2:
            full_failures += 1
        if c1 * c2 < cf1 * cf2:
            rect_strictly_cheaper_than_full += 1
    return {
        "trials": checks,
        "bound_failures": failures,
        "strict_inequality_cases": strict,
        "full_context_bound_checks": full_checks,
        "full_context_bound_failures": full_failures,
        "rect_cheaper_than_full_context_cases": rect_strictly_cheaper_than_full,
    }


def algebraic_pathology_scan() -> Dict[str, Any]:
    """Count empty/multiple/unique algebraic feedback solution cases.

    Scans all 4 one-state binary output maps (inputs/outputs binary, self-loop
    delta) against 4 zero-delay controllers (g(b)=b, g(b)=1-b, constant 0,
    constant 1; zeta=b, eta=0), for 16 region/controller pairs.
    """
    machines: List[Mealy] = []
    for l0 in (0, 1):
        for l1 in (0, 1):
            machines.append(
                Mealy(
                    states=(0,),
                    inputs=(0, 1),
                    outputs=(0, 1),
                    delta={(0, 0): 0, (0, 1): 0},
                    lam={(0, 0): l0, (0, 1): l1},
                    initial=0,
                )
            )
    g_maps = {
        "identity": {0: 0, 1: 1},
        "negation": {0: 1, 1: 0},
        "zero": {0: 0, 1: 0},
        "one": {0: 1, 1: 1},
    }
    from .core import FeedbackController, feedback_solution_counts

    counts_hist: Dict[str, int] = {"0": 0, "1": 0, "2": 0}
    well_defined = 0
    total = 0
    for gmap in g_maps.values():
        ctrl = FeedbackController(
            states=(0,),
            initial=(0,),
            ext_inputs=(0,),
            g={(0, 0, b): gmap[b] for b in (0, 1)},
            eta={(0, 0, b): 0 for b in (0, 1)},
            zeta={(0, 0, b): b for b in (0, 1)},
        )
        for m in machines:
            total += 1
            sizes = set(feedback_solution_counts(m, ctrl).values())
            assert len(sizes) == 1
            size = next(iter(sizes))
            counts_hist[str(size)] += 1
            if size == 1:
                well_defined += 1
    return {
        "region_controller_pairs": total,
        "solution_size_histogram": counts_hist,
        "well_defined_pairs": well_defined,
        "empty_solution_pairs": counts_hist["0"],
        "multiple_solution_pairs": counts_hist["2"],
    }
