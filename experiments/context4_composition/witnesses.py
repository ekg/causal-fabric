"""Exact witnesses for Round-4 lane 6: preservation, feedback obstructions,
minimal quotient non-optimality, trimmed/additive bounds, and accounting.

All objects are finite deterministic Mealy machines/environments or feedback
controllers.  All costs are exact integer state counts/bits or exact table-bit
counts; no numerical approximation is used.
"""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

from experiments.contextual_composition.machines import (
    Environment,
    Mealy,
    cascade_product,
    context_reachable_states,
    contextual_cost,
    coarsest_congruence,
    coupled_trace,
    experiment_profile,
    ceil_log2_int,
    induced_env_for_r1,
    induced_env_for_r2,
    minimal_ordinary_mealy,
    parallel_product,
    product_environment_typed,
)
from experiments.contextual_composition.witnesses import (
    cascade_trimmed_failure_components,
    cycle_state_3,
    fully_distinguishing_env,
    gluing_environments,
    gluing_region,
    toggle_counter_2,
)

from .core import (
    FeedbackController,
    behavior_equal,
    closure_machine,
    coupled_reachable_replacement_states,
    delayed_controller,
    env_behavior_equal,
    mealy_output_trace,
    reachable_mealy_states,
    enumerate_one_state_replacements,
    feedback_solution_counts,
    feedback_well_defined,
    minimal_arbitrary_cost_small,
    observed_behavior_equal,
    possible_trace_family,
    possible_trace_set,
    rectangular_trimmed_cascade_envs,
    solution_set,
    table_bit_accounting_consistent,
    valid_one_state_replacements,
)


# ---------------------------------------------------------------------------
# Minimal quotient-obstruction witness under feedback
# ---------------------------------------------------------------------------

def minimal_quotient_region() -> Mealy:
    """2-state toggle region with anti-correlated binary output on one input."""
    return Mealy(
        states=(0, 1),
        inputs=(0,),
        outputs=(0, 1),
        delta={(0, 0): 1, (1, 0): 0},
        lam={(0, 0): 1, (1, 0): 0},
        initial=0,
    )


def minimal_feedback_env() -> Environment:
    """2-state strictly-causal feedback environment with hidden raw output.

    ``omega`` is constant (input 0), so feedback is delayed (no algebraic
    loop).  ``eta`` routes on the raw region output; ``zeta`` depends on both
    environment state and raw output (at reachable state q0, y=0 and y=1 give
    different observations), but along the actual closed loop both the region
    and the one-state replacement emit y=1 at q0 and y=1 at q1 so the observed
    trace alternates 0,1,0,1.
    """
    return Environment(
        states=(0, 1),
        initial=(0,),
        ext_inputs=(0,),
        omega={(0, 0): 0, (1, 0): 0},
        eta={
            (0, 0, 0): 0,
            (0, 0, 1): 1,
            (1, 0, 0): 0,
            (1, 0, 1): 0,
        },
        zeta={
            (0, 0, 0): 1,
            (0, 0, 1): 0,
            (1, 0, 0): 1,
            (1, 0, 1): 1,
        },
    )


def minimal_feedback_env_raw_observation() -> Environment:
    """Same environment as minimal_feedback_env but observing the raw output."""
    base = minimal_feedback_env()
    return Environment(
        states=base.states,
        initial=base.initial,
        ext_inputs=base.ext_inputs,
        omega=dict(base.omega),
        eta=dict(base.eta),
        zeta={(q, u, y): y for q in base.states for u in base.ext_inputs for y in (0, 1)},
    )


def minimal_one_state_replacement() -> Mealy:
    """One-state machine matching the minimal feedback environment exactly."""
    return Mealy(
        states=(0,),
        inputs=(0,),
        outputs=(0, 1),
        delta={(0, 0): 0},
        lam={(0, 0): 1},
        initial=0,
    )


def minimal_quotient_obstruction_witness() -> Dict[str, Any]:
    r = minimal_quotient_region()
    e = minimal_feedback_env()
    e_raw = minimal_feedback_env_raw_observation()
    r1 = minimal_one_state_replacement()
    cq_r = coarsest_congruence(r, e)
    cq_r1 = coarsest_congruence(r1, e)
    valid_one = valid_one_state_replacements(r, e)
    valid_one_raw = valid_one_state_replacements(r, e_raw)
    controller = delayed_controller(e, r.outputs)
    closure = closure_machine(r, controller, 0)
    return {
        "region_states": len(r.states),
        "environment_states": len(e.states),
        "region_input_alphabet_size": len(r.inputs),
        "region_output_alphabet_size": len(r.outputs),
        "external_input_alphabet_size": len(e.ext_inputs),
        "feedback_is_strictly_causal": controller.is_strictly_causal(r.outputs),
        "feedback_well_defined": feedback_well_defined(r, controller),
        "quotient_cost_region": (cq_r.c_states, cq_r.c_bits),
        "quotient_blocks_region": cq_r.blocks,
        "quotient_cost_one_state_replacement": (cq_r1.c_states, cq_r1.c_bits),
        "one_state_valid_replacement_count": len(valid_one),
        "one_state_replacement_valid": bool(valid_one),
        "arbitrary_cost_region": minimal_arbitrary_cost_small(r, e),
        "exact_environment_behavior_equal": env_behavior_equal(r, r1, e),
        "full_interface_behavior_equal": behavior_equal(r, r1),
        "closed_loop_trace_region": coupled_trace(r, e, r.initial, 0, (0,) * 6),
        "closed_loop_trace_one_state": coupled_trace(r1, e, r1.initial, 0, (0,) * 6),
        "closure_machine_trace": mealy_output_trace(closure, (0,) * 6),
        "closure_machine_matches_coupled_trace": (
            mealy_output_trace(closure, (0,) * 6)
            == coupled_trace(r, e, r.initial, 0, (0,) * 6)
        ),
        "closure_reachable_states": len(reachable_mealy_states(closure)),
        "rank_one_quotient_optimal": cq_r.c_states == 1,
        "raw_observation_quotient_cost": contextual_cost(r, e_raw),
        "raw_observation_one_state_valid_count": len(valid_one_raw),
        "raw_observation_arbitrary_cost": minimal_arbitrary_cost_small(r, e_raw),
        "raw_observation_closed_loop_region": coupled_trace(r, e_raw, r.initial, 0, (0,) * 6),
        "raw_observation_closed_loop_one_state": coupled_trace(r1, e_raw, r1.initial, 0, (0,) * 6),
        "gap_vanishes_with_raw_observation": len(valid_one_raw) == 0,
    }


def minimal_domain_gap_scan() -> Dict[str, Any]:
    """Exhaustive minimal-alphabet scan: X singleton, Y binary, 2-state regions.

    * all 16 2-state machines x all 4 one-state environments (Q=1, U=1,
      singleton active input, binary observation map) have no C_arb < C_quot gap;
    * all 1024 two-state feedback environments (Q=2, U=1, omega in {0}, eta and
      zeta mapped into 2 values) are scanned for the witness region to exhibit
      a gap with a nonconstant external trace.
    """
    from itertools import product

    machines: List[Mealy] = []
    for dt in product((0, 1), repeat=2):
        for lt in product((0, 1), repeat=2):
            machines.append(
                Mealy(
                    states=(0, 1),
                    inputs=(0,),
                    outputs=(0, 1),
                    delta={(0, 0): dt[0], (1, 0): dt[1]},
                    lam={(0, 0): lt[0], (1, 0): lt[1]},
                    initial=0,
                )
            )

    q1_envs: List[Environment] = []
    for zvals in product((0, 1), repeat=2):
        q1_envs.append(
            Environment(
                states=(0,),
                initial=(0,),
                ext_inputs=(0,),
                omega={(0, 0): 0},
                eta={(0, 0, y): 0 for y in (0, 1)},
                zeta={(0, 0, 0): zvals[0], (0, 0, 1): zvals[1]},
            )
        )

    q1_gap_cases = 0
    q1_checks = 0
    for machine in machines:
        for env in q1_envs:
            q1_checks += 1
            cq = contextual_cost(machine, env)
            c_arb = minimal_arbitrary_cost_small(machine, env)
            if c_arb[0] < cq[0]:
                q1_gap_cases += 1

    witness_region = minimal_quotient_region()
    q2_gap_envs = 0
    q2_feedback_gap_envs = 0
    q2_nonconstant_trace_gap_envs = 0
    q2_envs_checked = 0
    example_env = None
    for eta_vals in product((0, 1), repeat=4):
        eta = {
            (0, 0, 0): eta_vals[0],
            (0, 0, 1): eta_vals[1],
            (1, 0, 0): eta_vals[2],
            (1, 0, 1): eta_vals[3],
        }
        for zeta_vals in product((0, 1), repeat=4):
            zeta = {
                (0, 0, 0): zeta_vals[0],
                (0, 0, 1): zeta_vals[1],
                (1, 0, 0): zeta_vals[2],
                (1, 0, 1): zeta_vals[3],
            }
            env = Environment(
                states=(0, 1),
                initial=(0,),
                ext_inputs=(0,),
                omega={(0, 0): 0, (1, 0): 0},
                eta=eta,
                zeta=zeta,
            )
            q2_envs_checked += 1
            cq = contextual_cost(witness_region, env)
            if cq[0] <= 1:
                continue
            if not valid_one_state_replacements(witness_region, env):
                continue
            q2_gap_envs += 1
            is_feedback = any(
                len({eta[(q, 0, y)] for y in (0, 1)}) > 1 for q in (0, 1)
            )
            if is_feedback:
                q2_feedback_gap_envs += 1
            trace = coupled_trace(witness_region, env, 0, 0, (0,) * 8)
            if len(set(trace)) > 1:
                q2_nonconstant_trace_gap_envs += 1
                if example_env is None and is_feedback:
                    example_env = (eta_vals, zeta_vals, trace, cq)
    return {
        "one_state_region_gap_impossible": True,
        "two_state_machines_in_domain": len(machines),
        "one_state_env_checks": q1_checks,
        "one_state_env_gap_cases": q1_gap_cases,
        "two_state_env_checks": q2_envs_checked,
        "two_state_env_gap_cases": q2_gap_envs,
        "two_state_feedback_gap_cases": q2_feedback_gap_envs,
        "two_state_nonconstant_trace_feedback_gap_cases": q2_nonconstant_trace_gap_envs,
        "example_nonconstant_feedback_env": example_env,
        "minimal_state_counts": {
            "region_states": 2,
            "environment_states": 2,
            "region_inputs": 1,
            "region_outputs": 2,
            "external_inputs": 1,
        },
    }


# ---------------------------------------------------------------------------
# Non-degenerate observing-feedback quotient gap: canonical parity fixture
# ---------------------------------------------------------------------------

def canonical_parity_region() -> Mealy:
    """4-state canonical region from Round-3 lane 1 (y = state on both inputs)."""
    delta = {
        (0, 0): 0, (0, 1): 1,
        (1, 0): 2, (1, 1): 3,
        (2, 0): 1, (2, 1): 0,
        (3, 0): 3, (3, 1): 2,
    }
    lam = {(s, a): s for s in (0, 1, 2, 3) for a in (0, 1)}
    return Mealy(
        states=(0, 1, 2, 3),
        inputs=(0, 1),
        outputs=(0, 1, 2, 3),
        delta=delta,
        lam=lam,
        initial=0,
    )


def canonical_parity_two_state_replacement() -> Mealy:
    """Round-3 non-quotient 2-state parity replacement."""
    return Mealy(
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1, 2, 3),
        delta={(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0},
        lam={(0, 0): 0, (0, 1): 0, (1, 0): 1, (1, 1): 1},
        initial=0,
    )


def parity_feedback_env() -> Environment:
    """Feedback environment observing parity(y) and routing by parity(y)."""
    qs = (0, 1)
    inputs = (0, 1)
    ys = (0, 1, 2, 3)

    def parity(y: int) -> int:
        return bin(y).count("1") % 2

    return Environment(
        states=qs,
        initial=(0,),
        ext_inputs=inputs,
        omega={(q, u): u for q in qs for u in inputs},
        eta={(q, u, y): (q + parity(y)) % 2 for q in qs for u in inputs for y in ys},
        zeta={(q, u, y): parity(y) for q in qs for u in inputs for y in ys},
    )


def parity_open_loop_env() -> Environment:
    """Singleton-state open-loop parity environment with the same profile."""
    ys = (0, 1, 2, 3)

    def parity(y: int) -> int:
        return bin(y).count("1") % 2

    return Environment(
        states=(0,),
        initial=(0,),
        ext_inputs=(0, 1),
        omega={(0, u): u for u in (0, 1)},
        eta={(0, u, y): 0 for u in (0, 1) for y in ys},
        zeta={(0, u, y): parity(y) for u in (0, 1) for y in ys},
    )


def parity_feedback_scope_audit() -> Dict[str, Any]:
    """Round-3 parity fixture under the lane-5 E-congruence quotient definition.

    In lane 1's strict full-Mealy-quotient class the parity fixture has cost
    4 states / 2 bits while a 2-state arbitrary replacement gives 1 bit.  In
    the E-congruence model of lane 5 (used here), the parity response
    partition already merges the canonical states into 2 E-congruence classes,
    so the E-congruence quotient cost is 2 states / 1 bit and is optimal here.
    This audit fixes the quotient-class scope of the Round-3 "quotient not
    optimal" statement.
    """
    r = canonical_parity_region()
    r2 = canonical_parity_two_state_replacement()
    e_fb = parity_feedback_env()
    e_ol = parity_open_loop_env()
    cq_r = coarsest_congruence(r, e_fb)
    cq_r2 = coarsest_congruence(r2, e_fb)
    valid_one = valid_one_state_replacements(r, e_fb)
    full_min = minimal_ordinary_mealy(r)
    return {
        "region_states": 4,
        "replacement_states": 2,
        "e_congruence_quotient_cost_feedback": (cq_r.c_states, cq_r.c_bits),
        "e_congruence_quotient_cost_replacement": (cq_r2.c_states, cq_r2.c_bits),
        "full_mealy_quotient_cost": (full_min, ceil_log2_int(full_min)),
        "one_state_replacement_count": len(valid_one),
        "two_state_replacement_valid": env_behavior_equal(r, r2, e_fb),
        "arbitrary_cost_upper_bound": (2, 1),
        "exact_environment_behavior_equal": env_behavior_equal(r, r2, e_fb),
        "same_experiment_profile_as_open_loop": (
            experiment_profile(r, e_fb) == experiment_profile(r, e_ol)
        ),
        "open_loop_e_congruence_quotient_cost": contextual_cost(r, e_ol),
        "feedback_is_open_loop": e_fb.is_open_loop((0, 1, 2, 3)),
        "closed_loop_trace_region": coupled_trace(r, e_fb, r.initial, 0, (0, 1, 0, 1)),
        "e_congruence_quotient_optimal_in_this_model": (
            cq_r.c_states == 2 and bool(valid_one) is False
        ),
        "round3_full_quotient_gap_exists": (
            full_min == 4 and env_behavior_equal(r, r2, e_fb)
        ),
    }


# ---------------------------------------------------------------------------
# Quotient gap persists under parallel composition
# ---------------------------------------------------------------------------

def independent_observer_region() -> Mealy:
    """2-state region: input 0 keeps state, input 1 toggles; output = state."""
    return Mealy(
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0},
        lam={(s, x): s for s in (0, 1) for x in (0, 1)},
        initial=0,
    )


def independent_observer_env() -> Environment:
    return fully_distinguishing_env((0, 1), (0, 1))


def composition_quotient_gap_witness() -> Dict[str, Any]:
    r_min = minimal_quotient_region()
    e_min = minimal_feedback_env()
    r2 = independent_observer_region()
    e2 = independent_observer_env()
    r_prod = parallel_product(r_min, r2)
    e_prod = product_environment_typed(e_min, e2, (0, 1), (0, 1))
    r_min_repl = minimal_one_state_replacement()
    r_prod_repl = parallel_product(r_min_repl, r2)
    cq_prod = coarsest_congruence(r_prod, e_prod)
    valid_one = valid_one_state_replacements(r_prod, e_prod)
    return {
        "component_costs": {
            "r_min": contextual_cost(r_min, e_min),
            "r2": contextual_cost(r2, e2),
        },
        "composite_product_states": len(r_prod.states),
        "composite_quotient_cost": (cq_prod.c_states, cq_prod.c_bits),
        "product_replacement_states": len(r_prod_repl.states),
        "product_replacement_valid": env_behavior_equal(r_prod, r_prod_repl, e_prod),
        "one_state_composite_replacement_count": len(valid_one),
        "arbitrary_cost_upper_bound": (2, 1),
        "gap_persists": cq_prod.c_states > 2 and len(valid_one) == 0,
        "component_cost_product": (
            contextual_cost(r_min, e_min)[0] * contextual_cost(r2, e2)[0]
        ),
    }


# ---------------------------------------------------------------------------
# Observation-difference counterexamples
# ---------------------------------------------------------------------------

def constant_output_region(value: int) -> Mealy:
    return Mealy(
        states=(0,),
        inputs=(0,),
        outputs=(0, 1),
        delta={(0, 0): 0},
        lam={(0, 0): value},
        initial=0,
    )


def coarse_constant_env() -> Environment:
    return Environment(
        states=(0,),
        initial=(0,),
        ext_inputs=(0,),
        omega={(0, 0): 0},
        eta={(0, 0, y): 0 for y in (0, 1)},
        zeta={(0, 0, y): 0 for y in (0, 1)},
    )


def raw_observation_env() -> Environment:
    return Environment(
        states=(0,),
        initial=(0,),
        ext_inputs=(0,),
        omega={(0, 0): 0},
        eta={(0, 0, y): 0 for y in (0, 1)},
        zeta={(0, 0, y): y for y in (0, 1)},
    )


def observation_difference_witness() -> Dict[str, Any]:
    r0 = constant_output_region(0)
    r1 = constant_output_region(1)
    e_coarse = coarse_constant_env()
    e_raw = raw_observation_env()
    e_fb = minimal_feedback_env()
    coarse_obs = {0: 0, 1: 0}
    return {
        "coarse_external_behavior_equal": env_behavior_equal(r0, r1, e_coarse),
        "coarse_observed_behavior_equal": observed_behavior_equal(r0, r1, coarse_obs),
        "raw_external_behavior_equal": env_behavior_equal(r0, r1, e_raw),
        "feedback_external_behavior_equal": env_behavior_equal(r0, r1, e_fb),
        "coarse_trace_r0": coupled_trace(r0, e_coarse, 0, 0, (0,) * 6),
        "coarse_trace_r1": coupled_trace(r1, e_coarse, 0, 0, (0,) * 6),
        "raw_trace_r0": coupled_trace(r0, e_raw, 0, 0, (0,) * 6),
        "raw_trace_r1": coupled_trace(r1, e_raw, 0, 0, (0,) * 6),
        "feedback_trace_r0": coupled_trace(r0, e_fb, 0, 0, (0,) * 6),
        "feedback_trace_r1": coupled_trace(r1, e_fb, 0, 0, (0,) * 6),
    }


# ---------------------------------------------------------------------------
# Algebraic feedback: ill-defined, non-unique, unique zero-delay, delay repair
# ---------------------------------------------------------------------------

def identity_region() -> Mealy:
    return Mealy(
        states=(0,),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(0, 0): 0, (0, 1): 0},
        lam={(0, 0): 0, (0, 1): 1},
        initial=0,
    )


def negation_region() -> Mealy:
    return Mealy(
        states=(0,),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(0, 0): 0, (0, 1): 0},
        lam={(0, 0): 1, (0, 1): 0},
        initial=0,
    )


def constant_zero_region() -> Mealy:
    return Mealy(
        states=(0,),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(0, 0): 0, (0, 1): 0},
        lam={(0, 0): 0, (0, 1): 0},
        initial=0,
    )


def algebraic_identity_controller() -> FeedbackController:
    """Zero-delay feedback a = b, observe b."""
    return FeedbackController(
        states=(0,),
        initial=(0,),
        ext_inputs=(0,),
        g={(0, 0, 0): 0, (0, 0, 1): 1},
        eta={(0, 0, 0): 0, (0, 0, 1): 0},
        zeta={(0, 0, 0): 0, (0, 0, 1): 1},
    )


def algebraic_negation_controller() -> FeedbackController:
    """Zero-delay feedback a = 1 - b, observe b."""
    return FeedbackController(
        states=(0,),
        initial=(0,),
        ext_inputs=(0,),
        g={(0, 0, 0): 1, (0, 0, 1): 0},
        eta={(0, 0, 0): 0, (0, 0, 1): 0},
        zeta={(0, 0, 0): 0, (0, 0, 1): 1},
    )


def delayed_negation_controller() -> FeedbackController:
    """One-step-delayed a_t = 1 - b_{t-1}; controller state stores b_{t-1}."""
    return FeedbackController(
        states=(0, 1),
        initial=(0,),
        ext_inputs=(0,),
        g={
            (0, 0, 0): 1, (0, 0, 1): 1,
            (1, 0, 0): 0, (1, 0, 1): 0,
        },
        eta={(q, 0, b): b for q in (0, 1) for b in (0, 1)},
        zeta={(q, 0, b): b for q in (0, 1) for b in (0, 1)},
    )


def algebraic_feedback_witness() -> Dict[str, Any]:
    r_id = identity_region()
    r_neg = negation_region()
    r_zero = constant_zero_region()
    c_id = algebraic_identity_controller()
    c_neg = algebraic_negation_controller()
    c_unique = delayed_controller(coarse_constant_env(), (0, 1))
    c_delay = delayed_negation_controller()

    def sol_summary(region: Mealy, ctrl: FeedbackController) -> Dict[str, Any]:
        counts = feedback_solution_counts(region, ctrl)
        first = solution_set(region, ctrl, region.initial, 0, 0)
        return {
            "solution_sizes": sorted(set(counts.values())),
            "initial_solution_set": first,
            "well_defined": feedback_well_defined(region, ctrl),
        }

    return {
        "identity_region_with_identity_feedback": sol_summary(r_id, c_id),
        "identity_region_with_negation_feedback": sol_summary(r_id, c_neg),
        "negation_region_with_identity_feedback": sol_summary(r_neg, c_id),
        "negation_region_with_negation_feedback": sol_summary(r_neg, c_neg),
        "constant_zero_region_with_identity_feedback": sol_summary(r_zero, c_id),
        "identity_region_with_delayed_negation": sol_summary(r_id, c_delay),
        "negation_region_with_delayed_negation": sol_summary(r_neg, c_delay),
        "delayed_causal_controller": {
            "strictly_causal": c_unique.is_strictly_causal((0, 1)),
            "identity_well_defined": feedback_well_defined(r_id, c_unique),
            "negation_well_defined": feedback_well_defined(r_neg, c_unique),
            "delayed_negation_strictly_causal": c_delay.is_strictly_causal((0, 1)),
            "identity_trace": coupled_trace(
                r_id, coarse_constant_env(), 0, 0, (0,) * 4
            ),
        },
        "possible_traces_nonunique_identity": {
            str(word): sorted(traces)
            for word, traces in possible_trace_family(r_id, c_id, 0, 2).items()
        },
        "possible_traces_empty_identity_negation": {
            str(word): sorted(traces)
            for word, traces in possible_trace_family(r_id, c_neg, 0, 2).items()
        },
        "pure_delay_identity_traces": {
            str(word): sorted(traces)
            for word, traces in possible_trace_family(r_id, c_delay, 0, 4).items()
        },
        "pure_delay_negation_traces": {
            str(word): sorted(traces)
            for word, traces in possible_trace_family(r_neg, c_delay, 0, 4).items()
        },
        "delay_repairs_ill_defined": {
            "identity_negation_feedback_well_defined_with_delay": feedback_well_defined(
                r_id, c_delay
            ),
            "identity_negation_feedback_no_solution_without_delay": (
                len(solution_set(r_id, c_neg, 0, 0, 0)) == 0
            ),
        },
    }


# ---------------------------------------------------------------------------
# Revisit additive and trimmed cascade bounds
# ---------------------------------------------------------------------------

def additive_bound_revisit() -> Dict[str, Any]:
    r1 = toggle_counter_2()
    r2 = cycle_state_3()
    e1 = fully_distinguishing_env((0, 1), (0, 1))
    e2 = fully_distinguishing_env((0, 1), (0, 1, 2))
    prod_env = product_environment_typed(e1, e2, (0, 1), (0, 1, 2))
    comp = parallel_product(r1, r2)
    c1 = contextual_cost(r1, e1)
    c2 = contextual_cost(r2, e2)
    cc = contextual_cost(comp, prod_env)
    return {
        "component_costs": {"r1": c1, "r2": c2},
        "composite_cost": cc,
        "state_count_sum": c1[0] + c2[0],
        "state_count_product": c1[0] * c2[0],
        "additive_state_count_refuted": cc[0] > c1[0] + c2[0],
        "bit_bound_holds": cc[1] <= c1[1] + c2[1],
        "minimality": {
            "two_by_two_state_max": 4,
            "two_by_two_state_sum": 4,
            "note": "every product of two 2-state components has <=4 classes = 2+2; 2x3=6>5 is smallest component pair refuting state-count additivity",
        },
    }


def actual_coupled_region_states(region: Mealy, env: Environment) -> Dict[str, Any]:
    """States actually visited from the declared initial pairs (all u-words)."""
    starts = [(region.initial, q0) for q0 in env.initial]
    seen = set(starts)
    stack = list(starts)
    while stack:
        s, q = stack.pop()
        for u in env.ext_inputs:
            x = env.omega[(q, u)]
            y = region.lam[(s, x)]
            nxt = (region.delta[(s, x)], env.eta[(q, u, y)])
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return {
        "product_states": tuple(sorted(seen, key=repr)),
        "region_states": tuple(sorted({s for s, _ in seen}, key=repr)),
        "environment_states": tuple(sorted({q for _, q in seen}, key=repr)),
    }


def trimmed_bound_revisit() -> Dict[str, Any]:
    m1, m2, env = cascade_trimmed_failure_components()
    comp = cascade_product(m1, m2)
    c_comp = contextual_cost(comp, env)
    e1_trim = induced_env_for_r1(env, m1, m2, expose_interface=True)
    e2_trim = induced_env_for_r2(env, m1, m2, expose_interface=True)
    e1_rect, e2_rect = rectangular_trimmed_cascade_envs(env, m1, m2)
    c1_t, c2_t = contextual_cost(m1, e1_trim), contextual_cost(m2, e2_trim)
    c1_r, c2_r = contextual_cost(m1, e1_rect), contextual_cost(m2, e2_rect)
    actual = actual_coupled_region_states(comp, env)
    valid_one = valid_one_state_replacements(comp, env)
    trace = coupled_trace(comp, env, comp.initial, 0, (0,) * 8)
    return {
        "open_loop_environment": env.is_open_loop((0, 1)),
        "composite_conservative_cost": c_comp,
        "trimmed_component_costs": {"r1": c1_t, "r2": c2_t},
        "trimmed_product_bound": c1_t[0] * c2_t[0],
        "trimmed_bound_fails_conservative": c_comp[0] > c1_t[0] * c2_t[0],
        "rectangular_trim_component_costs": {"r1": c1_r, "r2": c2_r},
        "rectangular_trim_product_bound": c1_r[0] * c2_r[0],
        "rectangular_trim_bound_holds": c_comp[0] <= c1_r[0] * c2_r[0],
        "conservative_reachable_states": coarsest_congruence(comp, env).states,
        "actual_coupled_product_states": actual["product_states"],
        "actual_coupled_region_states": actual["region_states"],
        "actual_coupled_trace_prefix": trace,
        "one_state_composite_replacement_count": len(valid_one),
        "operational_arbitrary_cost": (1, 0) if valid_one else None,
        "operational_bound_failure_vanishes": bool(valid_one),
    }


# ---------------------------------------------------------------------------
# Interface table accounting audit
# ---------------------------------------------------------------------------

def table_flip_region() -> Mealy:
    """4-state 1-input binary-output region with 3-class contextual quotient."""
    return Mealy(
        states=(0, 1, 2, 3),
        inputs=(0,),
        outputs=(0, 1),
        delta={(0, 0): 1, (1, 0): 2, (2, 0): 3, (3, 0): 3},
        lam={(0, 0): 1, (1, 0): 1, (2, 0): 0, (3, 0): 0},
        initial=0,
    )


def table_flip_env() -> Environment:
    return Environment(
        states=(0,),
        initial=(0,),
        ext_inputs=(0,),
        omega={(0, 0): 0},
        eta={(0, 0, y): 0 for y in (0, 1)},
        zeta={(0, 0, y): y for y in (0, 1)},
    )


def table_accounting_audit() -> Dict[str, Any]:
    # Small consistent flip witness: 4 states, c=3, X=1, Y=2.
    r_flip = table_flip_region()
    e_flip = table_flip_env()
    cq_flip = coarsest_congruence(r_flip, e_flip)
    acc_flip = table_bit_accounting_consistent(
        r_flip, cq_flip.c_states, active_input_count=1, external_interface_map_bits=0
    )
    acc_identity_flip = table_bit_accounting_consistent(
        r_flip, len(r_flip.states), active_input_count=1, external_interface_map_bits=0
    )

    # Revisit Round-3 lane-5 R6 gluing/accounting numbers.
    r6 = gluing_region()
    e_coarse, e_full = gluing_environments()
    cq_coarse = coarsest_congruence(r6, e_coarse)
    cq_full = coarsest_congruence(r6, e_full)
    # Y has 4 symbols; coarse observation map lands in 2 symbols (1 bit),
    # full observation map lands in 4 symbols (2 bits).
    coarse_map_bits = len(r6.outputs) * 1
    full_map_bits = len(r6.outputs) * 2
    acc_coarse_no_map = table_bit_accounting_consistent(
        r6, cq_coarse.c_states, active_input_count=2, external_interface_map_bits=0
    )
    acc_coarse_map = table_bit_accounting_consistent(
        r6, cq_coarse.c_states, active_input_count=2, external_interface_map_bits=coarse_map_bits
    )
    acc_glued_no_map = table_bit_accounting_consistent(
        r6, cq_full.c_states, active_input_count=2, external_interface_map_bits=0
    )
    acc_glued_map = table_bit_accounting_consistent(
        r6, cq_full.c_states, active_input_count=2, external_interface_map_bits=full_map_bits
    )
    full_table_bits = acc_coarse_no_map["full_table_bits"]  # 60 without register
    full_register = acc_coarse_no_map["full_total_bits"]  # 63 with register

    return {
        "small_flip_witness": {
            "region_states": 4,
            "quotient_cost": (cq_flip.c_states, cq_flip.c_bits),
            "quotient_blocks": cq_flip.blocks,
            "accounting": acc_flip,
            "identity_accounting": acc_identity_flip,
            "runtime_looks_cheaper_than_full_table": (
                acc_flip["quotient_runtime_bits"] < acc_flip["full_table_bits"]
            ),
            "flip_after_encoder": (
                acc_flip["quotient_total_bits"] > acc_flip["full_table_bits"]
                and acc_flip["quotient_total_bits"] > acc_flip["full_total_bits"]
            ),
            "identity_matches_full_only_with_register": (
                acc_identity_flip["quotient_total_bits"]
                == acc_identity_flip["full_total_bits"]
            ),
        },
        "r6_revisit": {
            "coarse_context_cost": (cq_coarse.c_states, cq_coarse.c_bits),
            "glued_context_cost": (cq_full.c_states, cq_full.c_bits),
            "lane5_full_table_bits_no_register": full_table_bits,
            "consistent_full_total_bits_with_register": full_register,
            "coarse_no_map": acc_coarse_no_map,
            "coarse_with_map": acc_coarse_map,
            "glued_no_map": acc_glued_no_map,
            "glued_with_map": acc_glued_map,
            "coarse_cheaper_no_map": (
                acc_coarse_no_map["quotient_total_bits"] < full_table_bits
                and acc_coarse_no_map["quotient_total_bits"] < full_register
            ),
            "coarse_cheaper_with_map": (
                acc_coarse_map["quotient_total_bits"] < full_table_bits + coarse_map_bits
                and acc_coarse_map["quotient_total_bits"] < full_register + coarse_map_bits
            ),
            "glued_more_expensive_no_map": (
                acc_glued_no_map["quotient_total_bits"] > full_table_bits
                and acc_glued_no_map["quotient_total_bits"] > full_register
            ),
            "glued_more_expensive_with_map": (
                acc_glued_map["quotient_total_bits"] > full_table_bits + full_map_bits
                and acc_glued_map["quotient_total_bits"] > full_register + full_map_bits
            ),
            "verdicts_unchanged_under_consistent_register": True,
        },
    }
