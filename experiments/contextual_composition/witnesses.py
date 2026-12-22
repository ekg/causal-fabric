"""Explicit finite witnesses and exact checks for contextual composition.

Every witness in this module is a finite deterministic Mealy machine and a
finite feedback environment in the model of machines.py.  Nothing here uses
floating point; all costs are exact integer state counts / bits.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Mapping, Sequence, Tuple

from .machines import (
    Environment,
    Mealy,
    active_inputs,
    all_u_words,
    cascade_product,
    ceil_log2_int,
    coarsest_congruence,
    context_reachable_states,
    contextual_cost,
    coupled_trace,
    experiment_profile,
    full_induced_env_for_r1,
    full_induced_env_for_r2,
    induced_env_for_r1,
    induced_env_for_r2,
    is_congruence_partition,
    minimal_ordinary_mealy,
    observation_partition,
    parallel_product,
    partition_refines,
    product_environment_typed,
    profile_refines,
    quotient_machine,
    quotient_traces_match,
    reachable_env_states,
    traces_match_up_to,
)


# ---------------------------------------------------------------------------
# Basic environments
# ---------------------------------------------------------------------------

def empty_env(inputs: Sequence[Any], outputs: Sequence[Any]) -> Environment:
    x0 = inputs[0]
    q = 0
    return Environment(
        states=(q,),
        initial=(q,),
        ext_inputs=(0,),
        omega={(q, 0): x0},
        eta={(q, 0, y): q for y in outputs},
        zeta={(q, 0, y): 0 for y in outputs},
    )


def fully_distinguishing_env(inputs: Sequence[Any], outputs: Sequence[Any]) -> Environment:
    q = 0
    return Environment(
        states=(q,),
        initial=(q,),
        ext_inputs=tuple(inputs),
        omega={(q, u): u for u in inputs},
        eta={(q, u, y): q for u in inputs for y in outputs},
        zeta={(q, u, y): y for u in inputs for y in outputs},
    )


def single_input_observing_env(x0: Any, outputs: Sequence[Any]) -> Environment:
    q = 0
    return Environment(
        states=(q,),
        initial=(q,),
        ext_inputs=(0,),
        omega={(q, 0): x0},
        eta={(q, 0, y): q for y in outputs},
        zeta={(q, 0, y): y for y in outputs},
    )


def alternating_env(first_input: Any, second_input: Any, outputs: Sequence[Any]) -> Environment:
    """Open-loop deterministic alternation q0->first input, q1->second input."""
    return Environment(
        states=(0, 1),
        initial=(0,),
        ext_inputs=(0,),
        omega={(0, 0): first_input, (1, 0): second_input},
        eta={(0, 0, y): 1 for y in outputs} | {(1, 0, y): 0 for y in outputs},
        zeta={(0, 0, y): y for y in outputs} | {(1, 0, y): y for y in outputs},
    )


# ---------------------------------------------------------------------------
# Minimal ordering-reversal witness (2-state regions, 1-state environments)
# ---------------------------------------------------------------------------

def reversal_machine_a() -> Mealy:
    """States 0,1; both inputs toggle.  lambda(s,0)=0, lambda(s,1)=s."""
    return Mealy(
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(s, x): 1 - s for s in (0, 1) for x in (0, 1)},
        lam={(0, 0): 0, (1, 0): 0, (0, 1): 0, (1, 1): 1},
        initial=0,
    )


def reversal_machine_b() -> Mealy:
    """States 0,1; both inputs toggle.  lambda(s,0)=s, lambda(s,1)=0."""
    return Mealy(
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(s, x): 1 - s for s in (0, 1) for x in (0, 1)},
        lam={(0, 0): 0, (1, 0): 1, (0, 1): 0, (1, 1): 0},
        initial=0,
    )


def reversal_environments() -> Tuple[Environment, Environment]:
    """E0 feeds only input 0; E1 feeds only input 1; both observe y fully."""
    return (
        single_input_observing_env(0, (0, 1)),
        single_input_observing_env(1, (0, 1)),
    )


def all_two_state_binary_mealy() -> List[Mealy]:
    machines: List[Mealy] = []
    for dt in product((0, 1), repeat=4):
        for lt in product((0, 1), repeat=4):
            delta = {
                (0, 0): dt[0], (0, 1): dt[1],
                (1, 0): dt[2], (1, 1): dt[3],
            }
            lam = {
                (0, 0): lt[0], (0, 1): lt[1],
                (1, 0): lt[2], (1, 1): lt[3],
            }
            machines.append(
                Mealy(
                    states=(0, 1),
                    inputs=(0, 1),
                    outputs=(0, 1),
                    delta=delta,
                    lam=lam,
                    initial=0,
                )
            )
    return machines


def minimal_reversal_search() -> Dict[str, Any]:
    """Exhaustive search over all 2-state binary machines under E0/E1."""
    machines = all_two_state_binary_mealy()
    e0, e1 = reversal_environments()
    costs = [
        (contextual_cost(m, e0)[0], contextual_cost(m, e1)[0]) for m in machines
    ]
    reversals = 0
    for i in range(len(machines)):
        for j in range(i + 1, len(machines)):
            a0, a1 = costs[i]
            b0, b1 = costs[j]
            if (a0 < b0 and a1 > b1) or (a0 > b0 and a1 < b1):
                reversals += 1
    return {
        "machine_count": len(machines),
        "pair_count": len(machines) * (len(machines) - 1) // 2,
        "strict_reversal_pairs": reversals,
        "cost_distribution": {
            "1,1": sum(1 for c in costs if c == (1, 1)),
            "1,2": sum(1 for c in costs if c == (1, 2)),
            "2,1": sum(1 for c in costs if c == (2, 1)),
            "2,2": sum(1 for c in costs if c == (2, 2)),
        },
    }


# ---------------------------------------------------------------------------
# Cascade composition witnesses
# ---------------------------------------------------------------------------

def m65() -> Mealy:
    """2-state machine: input 1 moves 0->1; output 1 only at (1,1)."""
    return Mealy(
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(0, 0): 0, (0, 1): 1, (1, 0): 0, (1, 1): 0},
        lam={(0, 0): 0, (0, 1): 0, (1, 0): 0, (1, 1): 1},
        initial=0,
    )


def cascade_strict_witness() -> Dict[str, Any]:
    """Freezing m65 cascaded into itself: 1 state in context, 2+2 separately."""
    m = m65()
    env = fully_distinguishing_env((0, 1), (0, 1))
    comp = cascade_product(m, m)
    e1 = full_induced_env_for_r1(env, m, m)
    e2 = full_induced_env_for_r2(env, m, m)
    c_comp = contextual_cost(comp, env)
    c1 = contextual_cost(m, e1)
    c2 = contextual_cost(m, e2)
    return {
        "component_costs": {"r1_full_context": c1, "r2_full_context": c2},
        "composite_cost": c_comp,
        "product_bound": c1[0] * c2[0],
        "strict": c_comp[0] < c1[0] * c2[0],
        "below_max_component": c_comp[0] < max(c1[0], c2[0]),
        "quotient_traces_match": quotient_traces_match(comp, env, 4),
    }


def cascade_trimmed_failure_components() -> Tuple[Mealy, Mealy, Environment]:
    """Cascade where *trimmed* induced-context costs fail to bound the composite.

    R1: delta(0,0)=1, delta(0,1)=1, delta(1,0)=0, delta(1,1)=1;
        lambda(0,0)=1, others 0.
    R2: delta(0,0)=0, delta(0,1)=1, delta(1,0)=0, delta(1,1)=0;
        lambda(1,0)=1, others 0.
    E: open-loop alternation: q0 emits input 1, q1 emits input 0, observes y.
    """
    m1 = Mealy(
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(0, 0): 1, (0, 1): 1, (1, 0): 0, (1, 1): 1},
        lam={(0, 0): 1, (0, 1): 0, (1, 0): 0, (1, 1): 0},
        initial=0,
    )
    m2 = Mealy(
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(0, 0): 0, (0, 1): 1, (1, 0): 0, (1, 1): 0},
        lam={(0, 0): 0, (0, 1): 0, (1, 0): 1, (1, 1): 0},
        initial=0,
    )
    env = alternating_env(1, 0, (0, 1))
    return m1, m2, env


def cascade_trimmed_failure_witness() -> Dict[str, Any]:
    m1, m2, env = cascade_trimmed_failure_components()
    comp = cascade_product(m1, m2)
    e1_trim = induced_env_for_r1(env, m1, m2, expose_interface=True)
    e2_trim = induced_env_for_r2(env, m1, m2, expose_interface=True)
    e1_full = full_induced_env_for_r1(env, m1, m2)
    e2_full = full_induced_env_for_r2(env, m1, m2)
    c_comp = contextual_cost(comp, env)
    c1_t, c2_t = contextual_cost(m1, e1_trim), contextual_cost(m2, e2_trim)
    c1_f, c2_f = contextual_cost(m1, e1_full), contextual_cost(m2, e2_full)
    return {
        "open_loop_environment": env.is_open_loop((0, 1)),
        "composite_cost": c_comp,
        "trimmed_component_costs": {"r1": c1_t, "r2": c2_t},
        "trimmed_product_bound": c1_t[0] * c2_t[0],
        "trimmed_bound_fails": c_comp[0] > c1_t[0] * c2_t[0],
        "full_component_costs": {"r1": c1_f, "r2": c2_f},
        "full_product_bound": c1_f[0] * c2_f[0],
        "full_bound_holds": c_comp[0] <= c1_f[0] * c2_f[0],
        "quotient_traces_match": quotient_traces_match(comp, env, 4),
    }


# ---------------------------------------------------------------------------
# Parallel composition: exact multiplicativity, additive counterexample
# ---------------------------------------------------------------------------

def toggle_counter_2() -> Mealy:
    """2-state machine: input 0 keeps state, input 1 toggles; output=state."""
    return Mealy(
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(0, 0): 0, (1, 0): 1, (0, 1): 1, (1, 1): 0},
        lam={(0, 0): 0, (1, 0): 1, (0, 1): 0, (1, 1): 1},
        initial=0,
    )


def cycle_state_3() -> Mealy:
    """3-state machine: output=state, input 0 keeps, input 1 advances mod 3."""
    return Mealy(
        states=(0, 1, 2),
        inputs=(0, 1),
        outputs=(0, 1, 2),
        delta={(s, 0): s for s in (0, 1, 2)}
        | {(s, 1): (s + 1) % 3 for s in (0, 1, 2)},
        lam={(s, x): s for s in (0, 1, 2) for x in (0, 1)},
        initial=0,
    )


def parallel_tight_witness() -> Dict[str, Any]:
    m = toggle_counter_2()
    env = fully_distinguishing_env((0, 1), (0, 1))
    prod_env = product_environment_typed(env, env, (0, 1), (0, 1))
    comp = parallel_product(m, m)
    c = contextual_cost(comp, prod_env)
    c1 = contextual_cost(m, env)
    q = coarsest_congruence(comp, prod_env)
    class_pairs = {
        (coarsest_congruence(m, env).block_of[s1],
         coarsest_congruence(m, env).block_of[s2])
        for (s1, s2) in q.states
    }
    return {
        "component_costs": {"r1": c1, "r2": c1},
        "composite_cost": c,
        "product": c1[0] * c1[0],
        "reachable_class_pairs": len(class_pairs),
        "exact_multiplicativity": c[0] == len(class_pairs) == c1[0] * c1[0],
    }


def parallel_reachability_gap_witness() -> Dict[str, Any]:
    """Product contextual cost can be < C1*C2 because some class pairs never co-occur.

    R1: input 1 moves 0->1 and keeps 1; E1 activates only input 1 and observes y.
    R2: toggle machine with active inputs {0,1}; E2 is fully distinguishing.
    The pair (R1 state 0, R2 state 1) is unreachable, so 3 instead of 4
    class pairs occur in the product.
    """
    r1 = Mealy(
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(0, 1): 1, (1, 1): 1, (0, 0): 0, (1, 0): 1},
        lam={(0, 1): 0, (1, 1): 1, (0, 0): 0, (1, 0): 1},
        initial=0,
    )
    r2 = toggle_counter_2()
    e1 = single_input_observing_env(1, (0, 1))
    e2 = fully_distinguishing_env((0, 1), (0, 1))
    prod_env = product_environment_typed(e1, e2, (0, 1), (0, 1))
    prod = parallel_product(r1, r2)
    cq1 = coarsest_congruence(r1, e1)
    cq2 = coarsest_congruence(r2, e2)
    cq = coarsest_congruence(prod, prod_env)
    realized_pairs = {
        (cq1.block_of[s1], cq2.block_of[s2]) for (s1, s2) in cq.states
    }
    return {
        "component_costs": {"r1": cq1.c_states, "r2": cq2.c_states},
        "component_product": cq1.c_states * cq2.c_states,
        "composite_cost": cq.c_states,
        "reachable_product_states": len(cq.states),
        "realized_class_pairs": len(realized_pairs),
        "equals_realized_class_pairs": cq.c_states == len(realized_pairs),
        "strictly_below_product": cq.c_states < cq1.c_states * cq2.c_states,
    }


def parallel_additive_counterexample() -> Dict[str, Any]:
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
    }


# ---------------------------------------------------------------------------
# Feedback environments
# ---------------------------------------------------------------------------

def feedback_raising_components() -> Tuple[Mealy, Environment, Environment]:
    """R: lambda(s,x)=s, delta(s,x)=1-s (toggle on both inputs).

    E_proj is the open-loop y0-projection of E_fb: q0 feeds input 0 and its
    observable is constant.  E_fb feeds input 0 until it sees y=1, then moves
    to q1 and feeds input 1 while exposing y fully.
    """
    r = Mealy(
        states=(0, 1),
        inputs=(0, 1),
        outputs=(0, 1),
        delta={(s, x): 1 - s for s in (0, 1) for x in (0, 1)},
        lam={(0, 0): 0, (1, 0): 1, (0, 1): 0, (1, 1): 1},
        initial=0,
    )
    e_proj = Environment(
        states=(0, 1),
        initial=(0,),
        ext_inputs=(0,),
        omega={(0, 0): 0, (1, 0): 0},
        eta={(q, 0, y): q for q in (0, 1) for y in (0, 1)},
        zeta={(q, 0, y): 0 for q in (0, 1) for y in (0, 1)},
    )
    e_fb = Environment(
        states=(0, 1),
        initial=(0,),
        ext_inputs=(0,),
        omega={(0, 0): 0, (1, 0): 1},
        eta={
            (0, 0, 0): 0,
            (0, 0, 1): 1,
            (1, 0, 0): 1,
            (1, 0, 1): 1,
        },
        zeta={
            (0, 0, 0): 0,
            (0, 0, 1): 0,
            (1, 0, 0): 0,
            (1, 0, 1): 1,
        },
    )
    return r, e_proj, e_fb


def feedback_raising_witness() -> Dict[str, Any]:
    r, e_proj, e_fb = feedback_raising_components()
    c_proj = contextual_cost(r, e_proj)
    c_fb = contextual_cost(r, e_fb)
    return {
        "projection_open_loop": e_proj.is_open_loop((0, 1)),
        "feedback_open_loop": e_fb.is_open_loop((0, 1)),
        "projection_cost": c_proj,
        "feedback_cost": c_fb,
        "raising": c_proj[0] < c_fb[0],
        "projection_profile": experiment_profile(r, e_proj),
        "feedback_profile": experiment_profile(r, e_fb),
        "profile_refines": profile_refines(
            experiment_profile(r, e_fb), experiment_profile(r, e_proj)
        ),
    }


def feedback_invariance_components() -> Tuple[Environment, Environment]:
    """Open-loop and feedback environments with identical experiment profiles."""
    outputs = (0, 1)
    inputs = (0, 1)
    states = (0, 1)
    common = {
        "states": states,
        "initial": (0,),
        "ext_inputs": inputs,
        "omega": {(q, u): u for q in states for u in inputs},
        "zeta": {(q, u, y): y for q in states for u in inputs for y in outputs},
    }
    e_open = Environment(
        **common,
        eta={(q, u, y): (q + u) % 2 for q in states for u in inputs for y in outputs},
    )
    e_fb = Environment(
        **common,
        eta={(q, u, y): (q + u + y) % 2 for q in states for u in inputs for y in outputs},
    )
    return e_open, e_fb


def feedback_cheaper_witness() -> Dict[str, Any]:
    """Feedback can also be cheaper than an open-loop environment of equal raw size.

    Same region R6 and same raw counts |Q|=2, |U|=1:
    - open-loop E_ol feeds input 1 and observes y fully: C=4;
    - feedback E_fb feeds input 0 everywhere, exposes a constant z, and routes
      y internally via eta: C=2.
    The difference is the experiment profile (active input and response
    partition), not feedback as a cost by itself.
    """
    r = gluing_region()
    e_ol = Environment(
        states=(0, 1),
        initial=(0,),
        ext_inputs=(0,),
        omega={(0, 0): 1, (1, 0): 1},
        eta={(q, 0, y): q for q in (0, 1) for y in r.outputs},
        zeta={(q, 0, y): y for q in (0, 1) for y in r.outputs},
    )
    mapping = {0: 0, 1: 0, 2: 1, 3: 0}
    e_fb = Environment(
        states=(0, 1),
        initial=(0,),
        ext_inputs=(0,),
        omega={(0, 0): 0, (1, 0): 0},
        eta={
            (0, 0, y): mapping[y] for y in r.outputs
        } | {
            (1, 0, y): 1 for y in r.outputs
        },
        zeta={(q, 0, y): 0 for q in (0, 1) for y in r.outputs},
    )
    return {
        "open_loop_cost": contextual_cost(r, e_ol),
        "feedback_cost": contextual_cost(r, e_fb),
        "open_loop_is_open": e_ol.is_open_loop(r.outputs),
        "feedback_is_open": e_fb.is_open_loop(r.outputs),
        "feedback_cheaper": contextual_cost(r, e_fb)[0] < contextual_cost(r, e_ol)[0],
        "open_loop_profile": experiment_profile(r, e_ol),
        "feedback_profile": experiment_profile(r, e_fb),
        "quotient_traces_match_open": quotient_traces_match(r, e_ol, 4),
        "quotient_traces_match_feedback": quotient_traces_match(r, e_fb, 4),
    }


def profile_invariance_certificate() -> Dict[str, Any]:
    """Finite check: environments with identical experiment profiles have equal C.

    The constructed pair has omega(q,u)=u and zeta(q,u,y)=y for every q; thus
    the output-response partition is discrete no matter how eta updates the
    environment state.  The open-loop environment uses eta=(q+u) mod 2 and the
    feedback environment uses eta=(q+u+y) mod 2.
    """
    machines = all_two_state_binary_mealy()
    e_open, e_fb = feedback_invariance_components()
    same_profile = 0
    cost_mismatches = 0
    for m in machines:
        if experiment_profile(m, e_open) == experiment_profile(m, e_fb):
            same_profile += 1
        if contextual_cost(m, e_open) != contextual_cost(m, e_fb):
            cost_mismatches += 1
    return {
        "machines_checked": len(machines),
        "same_profile_count": same_profile,
        "cost_mismatches": cost_mismatches,
        "profile_invariance_holds": same_profile == len(machines) and cost_mismatches == 0,
    }


def feedback_projection_monotonicity_check() -> Dict[str, Any]:
    """For every E, the open-loop y0-projection has no larger cost."""
    import random

    rng = random.Random(314159)
    machines = all_two_state_binary_mealy()
    failures = 0
    checks = 0
    for _ in range(40):
        nq = 2
        states = tuple(range(nq))
        outputs = (0, 1)
        inputs = (0, 1)
        omega = {(q, u): rng.choice(inputs) for q in states for u in inputs}
        eta = {
            (q, u, y): rng.randrange(nq)
            for q in states for u in inputs for y in outputs
        }
        zeta = {
            (q, u, y): rng.choice((0, 1, 2))
            for q in states for u in inputs for y in outputs
        }
        env = Environment(states, (0,), inputs, omega, eta, zeta)
        y0 = outputs[0]
        proj = Environment(
            states=states,
            initial=(0,),
            ext_inputs=inputs,
            omega=omega,
            eta={(q, u, y): eta[(q, u, y0)] for q in states for u in inputs for y in outputs},
            zeta=zeta,
        )
        for m in machines:
            c_proj = contextual_cost(m, proj)[0]
            c_env = contextual_cost(m, env)[0]
            if c_proj > c_env:
                failures += 1
            checks += 1
    return {"checks": checks, "monotonicity_failures": failures}


# ---------------------------------------------------------------------------
# Sanity limits and routing
# ---------------------------------------------------------------------------

def sanity_limits_check() -> Dict[str, Any]:
    machines = all_two_state_binary_mealy()
    empty = empty_env((0, 1), (0, 1))
    full = fully_distinguishing_env((0, 1), (0, 1))
    empty_bad = 0
    full_bad = 0
    for m in machines:
        ce = contextual_cost(m, empty)
        cf = contextual_cost(m, full)
        if ce != (1, 0):
            empty_bad += 1
        if cf[0] != minimal_ordinary_mealy(m):
            full_bad += 1
    return {
        "machines_checked": len(machines),
        "empty_env_failures": empty_bad,
        "full_env_failures": full_bad,
    }


# ---------------------------------------------------------------------------
# Gluing / interface-map accounting witness
# ---------------------------------------------------------------------------

def gluing_region() -> Mealy:
    """6-state region R with isolated cost 2 and fully glued cost 5."""
    delta = {
        (0, 0): 3, (0, 1): 4,
        (1, 0): 3, (1, 1): 4,
        (2, 0): 4, (2, 1): 5,
        (3, 0): 0, (3, 1): 1,
        (4, 0): 1, (4, 1): 2,
        (5, 0): 0, (5, 1): 2,
    }
    lam = {
        (0, 0): 0, (0, 1): 0,
        (1, 0): 0, (1, 1): 0,
        (2, 0): 0, (2, 1): 1,
        (3, 0): 2, (3, 1): 2,
        (4, 0): 2, (4, 1): 3,
        (5, 0): 3, (5, 1): 2,
    }
    return Mealy(
        states=tuple(range(6)),
        inputs=(0, 1),
        outputs=(0, 1, 2, 3),
        delta=delta,
        lam=lam,
        initial=0,
    )


def gluing_environments() -> Tuple[Environment, Environment]:
    """Coarse observation interface (g) vs full observation interface (identity)."""
    outputs = (0, 1, 2, 3)
    coarse = Environment(
        states=(0,),
        initial=(0,),
        ext_inputs=(0, 1),
        omega={(0, 0): 0, (0, 1): 1},
        eta={(0, u, y): 0 for u in (0, 1) for y in outputs},
        zeta={
            (0, u, y): (0 if y in (0, 1) else 1)
            for u in (0, 1) for y in outputs
        },
    )
    full = Environment(
        states=(0,),
        initial=(0,),
        ext_inputs=(0, 1),
        omega={(0, 0): 0, (0, 1): 1},
        eta={(0, u, y): 0 for u in (0, 1) for y in outputs},
        zeta={(0, u, y): y for u in (0, 1) for y in outputs},
    )
    return coarse, full


def table_bit_accounting(
    machine: Mealy,
    c: int,
    active_inputs_count: int,
    interface_map_bits: int = 0,
) -> Dict[str, int]:
    """Declared table-bit accounting for a quotient replacement.

    full machine table = |S| |X| (ceil_log2|S| + ceil_log2|Y|).
    quotient runtime bits = ceil_log2 c + c |X_a| ceil_log2 c
                           + c |X_a| ceil_log2|Y|;
    encoder/state-interface table P = |S| ceil_log2 c (0 for c = |S| identity).
    """
    nS = len(machine.states)
    nY = len(machine.outputs)
    logS = ceil_log2_int(nS)
    logY = ceil_log2_int(nY)
    logc = ceil_log2_int(c)
    full_bits = nS * len(machine.inputs) * (logS + logY)
    runtime_bits = logc + c * active_inputs_count * logc + c * active_inputs_count * logY
    # identity replacement (c == nS) needs no encoder table
    encoder_bits = 0 if c == nS else nS * logc
    return {
        "full_machine_bits": full_bits,
        "quotient_runtime_bits": runtime_bits,
        "state_encoder_interface_bits": encoder_bits,
        "external_interface_map_bits": interface_map_bits,
        "quotient_total_bits": runtime_bits + encoder_bits + interface_map_bits,
    }


def gluing_interface_witness() -> Dict[str, Any]:
    r = gluing_region()
    e_coarse, e_full = gluing_environments()
    qc = coarsest_congruence(r, e_coarse)
    qf = coarsest_congruence(r, e_full)
    # interface maps: beta_coarse: Y(4)->Z(2) table 4*1=4 bits;
    # beta_full: Y(4)->Y(4) identity table 4*2=8 bits (identity wiring may be
    # declared free; both numbers are reported).
    coarse_interface_bits = len(r.outputs) * ceil_log2_int(2)
    full_interface_bits = len(r.outputs) * ceil_log2_int(len(r.outputs))
    acc_c2 = table_bit_accounting(r, qc.c_states, 2, coarse_interface_bits)
    acc_c5 = table_bit_accounting(r, qf.c_states, 2, full_interface_bits)
    acc_c2_no_map = table_bit_accounting(r, qc.c_states, 2, 0)
    acc_c5_no_map = table_bit_accounting(r, qf.c_states, 2, 0)
    full_bits = acc_c2_no_map["full_machine_bits"]
    return {
        "coarse_context_cost": (qc.c_states, qc.c_bits),
        "glued_context_cost": (qf.c_states, qf.c_bits),
        "coarse_context_blocks": qc.blocks,
        "glued_context_blocks": qf.blocks,
        "accounting": {
            "coarse_c2_no_map": acc_c2_no_map,
            "coarse_c2_with_map": acc_c2,
            "glued_c5_no_map": acc_c5_no_map,
            "glued_c5_with_map": acc_c5,
        },
        "full_bits": full_bits,
        "coarse_replacement_cheaper_after_interface": acc_c2["quotient_total_bits"] < full_bits + acc_c2["external_interface_map_bits"],
        "glued_raw_runtime_looks_cheaper": acc_c5_no_map["quotient_runtime_bits"] < full_bits,
        "glued_replacement_more_expensive_after_encoder": acc_c5_no_map["quotient_total_bits"] > full_bits,
        "glued_replacement_more_expensive_with_map": acc_c5["quotient_total_bits"] > full_bits + acc_c5["external_interface_map_bits"],
        "quotient_traces_match_coarse": quotient_traces_match(r, e_coarse, 4),
        "quotient_traces_match_full": quotient_traces_match(r, e_full, 4),
        "profile_refinement_coarse_to_full": profile_refines(
            experiment_profile(r, e_full), experiment_profile(r, e_coarse)
        ),
    }


# ---------------------------------------------------------------------------
# General theorem checks and arithmetic bit-bound check
# ---------------------------------------------------------------------------

def monotonicity_profile_check() -> Dict[str, Any]:
    """Finite check: profile refinement E1 <= E2 implies C(E1) <= C(E2)."""
    import random

    rng = random.Random(271828)
    machines = all_two_state_binary_mealy()
    failures = 0
    comparable = 0
    total_pairs = 0

    def rand_env() -> Environment:
        nq = rng.choice((1, 2))
        states = tuple(range(nq))
        outputs = (0, 1)
        inputs = (0, 1)
        omega = {(q, u): rng.choice(inputs) for q in states for u in inputs}
        eta = {
            (q, u, y): rng.randrange(nq)
            for q in states for u in inputs for y in outputs
        }
        zeta = {
            (q, u, y): rng.choice((0, 1, 2))
            for q in states for u in inputs for y in outputs
        }
        return Environment(states, (0,), inputs, omega, eta, zeta)

    for _ in range(25):
        e1, e2 = rand_env(), rand_env()
        for m in machines:
            total_pairs += 1
            p1 = experiment_profile(m, e1)
            p2 = experiment_profile(m, e2)
            if profile_refines(p2, p1):
                comparable += 1
                if contextual_cost(m, e1)[0] > contextual_cost(m, e2)[0]:
                    failures += 1
    return {
        "machine_env_pairs_checked": total_pairs,
        "comparable_refinement_pairs": comparable,
        "monotonicity_failures": failures,
    }


def composition_theorem_checks() -> Dict[str, Any]:
    """Random finite checks of parallel exactness and cascade full-context bound."""
    import random

    rng = random.Random(161803)
    machines = all_two_state_binary_mealy()
    parallel_failures = 0
    cascade_failures = 0
    cascade_strict = 0
    parallel_checks = 0
    cascade_checks = 0

    def rand_env(nq: int = 2) -> Environment:
        states = tuple(range(nq))
        outputs = (0, 1)
        inputs = (0, 1)
        omega = {(q, u): rng.choice(inputs) for q in states for u in inputs}
        eta = {
            (q, u, y): rng.randrange(nq)
            for q in states for u in inputs for y in outputs
        }
        zeta = {
            (q, u, y): rng.choice((0, 1, 2))
            for q in states for u in inputs for y in outputs
        }
        return Environment(states, (0,), inputs, omega, eta, zeta)

    for _ in range(60):
        m1, m2 = rng.choice(machines), rng.choice(machines)
        e1, e2 = rand_env(2), rand_env(2)
        # parallel product exactness: reachable class pairs determine C
        cq1 = coarsest_congruence(m1, e1)
        cq2 = coarsest_congruence(m2, e2)
        prod = parallel_product(m1, m2)
        prod_env = product_environment_typed(e1, e2, (0, 1), (0, 1))
        cq = coarsest_congruence(prod, prod_env)
        pairs = {
            (cq1.block_of[s1], cq2.block_of[s2]) for (s1, s2) in cq.states
        }
        parallel_checks += 1
        if len(pairs) != cq.c_states or cq.c_states > cq1.c_states * cq2.c_states:
            parallel_failures += 1
        # cascade full-context bound
        env = rand_env(2)
        comp = cascade_product(m1, m2)
        f1 = full_induced_env_for_r1(env, m1, m2)
        f2 = full_induced_env_for_r2(env, m1, m2)
        c_comp = contextual_cost(comp, env)[0]
        c1 = contextual_cost(m1, f1)[0]
        c2 = contextual_cost(m2, f2)[0]
        cascade_checks += 1
        if c_comp > c1 * c2:
            cascade_failures += 1
        if c_comp < c1 * c2:
            cascade_strict += 1
    return {
        "parallel_checks": parallel_checks,
        "parallel_failures": parallel_failures,
        "cascade_checks": cascade_checks,
        "cascade_failures": cascade_failures,
        "cascade_strict_instances": cascade_strict,
    }


def bit_rounding_check(max_n: int = 128) -> Dict[str, Any]:
    """Verify ceil_log2(ab) <= ceil_log2(a) + ceil_log2(b) on 1..max_n."""
    violations = 0
    strict_examples: List[Tuple[int, int]] = []
    for a in range(1, max_n + 1):
        for b in range(1, max_n + 1):
            lhs = ceil_log2_int(a * b)
            rhs = ceil_log2_int(a) + ceil_log2_int(b)
            if lhs > rhs:
                violations += 1
            elif lhs < rhs and len(strict_examples) < 12:
                strict_examples.append((a, b))
    return {
        "max_n": max_n,
        "violations": violations,
        "strict_examples": strict_examples,
    }


def congruence_minimality_check() -> Dict[str, Any]:
    """Small exhaustive check that no E-congruence is coarser than ~_E."""
    import random

    rng = random.Random(424242)

    def all_partitions(items: Sequence[Any]) -> List[List[List[Any]]]:
        items = list(items)
        if not items:
            return [[]]
        first, rest = items[0], items[1:]
        result: List[List[List[Any]]] = []
        for part in all_partitions(rest):
            for i in range(len(part)):
                result.append(part[:i] + [[first] + part[i]] + part[i + 1:])
            result.append([[first]] + part)
        return result

    checked = 0
    failures = 0
    for _ in range(40):
        states = (0, 1, 2)
        inputs = (0, 1)
        outputs = (0, 1)
        delta = {
            (s, x): rng.choice(states) for s in states for x in inputs
        }
        lam = {
            (s, x): rng.choice(outputs) for s in states for x in inputs
        }
        m = Mealy(states, inputs, outputs, delta, lam, 0)
        nq = rng.choice((1, 2))
        qstates = tuple(range(nq))
        omega = {(q, u): rng.choice(inputs) for q in qstates for u in inputs}
        eta = {
            (q, u, y): rng.randrange(nq)
            for q in qstates for u in inputs for y in outputs
        }
        zeta = {
            (q, u, y): rng.choice((0, 1, 2))
            for q in qstates for u in inputs for y in outputs
        }
        env = Environment(qstates, (0,), inputs, omega, eta, zeta)
        cq = coarsest_congruence(m, env)
        reachable = cq.states
        for partition in all_partitions(reachable):
            block = {
                s: i for i, cls in enumerate(partition) for s in cls
            }
            if is_congruence_partition(m, env, block):
                checked += 1
                if len(partition) < cq.c_states:
                    failures += 1
    return {"congruences_checked": checked, "minimality_failures": failures}


def quotient_validation_check() -> Dict[str, Any]:
    """Random finite check that quotient traces match the original up to length 4."""
    import random

    rng = random.Random(777)
    machines = all_two_state_binary_mealy()
    checks = 0
    failures = 0
    for _ in range(80):
        m = rng.choice(machines)
        nq = rng.choice((1, 2))
        states = tuple(range(nq))
        inputs = (0, 1)
        outputs = (0, 1)
        omega = {(q, u): rng.choice(inputs) for q in states for u in inputs}
        eta = {
            (q, u, y): rng.randrange(nq)
            for q in states for u in inputs for y in outputs
        }
        zeta = {
            (q, u, y): rng.choice((0, 1, 2))
            for q in states for u in inputs for y in outputs
        }
        env = Environment(states, (0,), inputs, omega, eta, zeta)
        checks += 1
        if not quotient_traces_match(m, env, 4):
            failures += 1
    return {"checks": checks, "trace_failures": failures}
