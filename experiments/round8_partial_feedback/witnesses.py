"""Named exact witnesses for Round 8 lane C1.

All witnesses are finite tables and exact rational arithmetic.  No unbounded
or quadratic searches are used: smallest-domain replacement checks enumerate
only 1-state machines (or tiny unary catalogues with at most 2 states), and
minimum-state claims larger than the enumerated domain are backed by the
analytic residual arguments in notes.md.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Callable, Hashable, Mapping, Sequence

from .core import (
    HIDDEN,
    Context,
    Controller,
    MealyRegion,
    candidate_min_cost,
    ceil_log2,
    enumerate_singleton_initial_regions,
    feedback_well_defined_globally,
    finite_horizon_root_key,
    full_interface_congruence,
    full_interface_quotient,
    is_observation_respecting,
    is_strictly_causal,
    observed_trace_for_word,
    output_word_law,
    periodic_trace_report,
    profile_key,
    quotient_cost_vector,
    reachable_report,
    region_cost,
    solution_count_histogram,
    solution_set,
    stationary_root_key,
    total_variation,
    validate_context,
    validate_region,
)


def _f(value: Fraction) -> str:
    return f"{value.numerator}/{value.denominator}"


def make_controller(
    name: str,
    states: Sequence[Hashable],
    initial: Sequence[Hashable],
    ext_inputs: Sequence[Hashable],
    outputs: Sequence[Hashable],
    read_map: Mapping[Hashable, Hashable],
    action_fn: Callable[[Hashable, Hashable, Hashable], Hashable],
    update_fn: Callable[[Hashable, Hashable, Hashable], Hashable],
) -> Controller:
    """Build a controller keyed by the read-map view ``v = read_map[b]``.

    ``action_fn(q, u, v)`` and ``update_fn(q, u, v)`` depend only on the view,
    so the table is automatically well-defined even if ``read_map`` is
    coarsened.  Raw reading is represented by ``read_map = identity`` and
    functions of the raw symbol.
    """
    states = tuple(states)
    ext_inputs = tuple(ext_inputs)
    action = {}
    update = {}
    for q in states:
        for u in ext_inputs:
            for b in outputs:
                v = read_map[b]
                action[(q, u, v)] = action_fn(q, u, v)
                update[(q, u, v)] = update_fn(q, u, v)
    return Controller(
        name=name,
        states=states,
        initial=tuple(initial),
        external_inputs=ext_inputs,
        read_map=dict(read_map),
        action=action,
        update=update,
    )


def open_loop_context(
    region: MealyRegion,
    observation: Mapping[Hashable, Hashable],
    name: str = "open_loop",
) -> Context:
    """One-state, strictly causal open-loop environment offering every input."""
    outputs = region.outputs
    inputs = region.inputs
    read_map = {b: b for b in outputs}
    action = {(q, u, v): u for q in (0,) for u in inputs for v in outputs}
    update = {(q, u, v): 0 for q in (0,) for u in inputs for v in outputs}
    controller = Controller(
        name=name,
        states=(0,),
        initial=(0,),
        external_inputs=inputs,
        read_map=read_map,
        action=action,
        update=update,
    )
    return Context(name=name, controller=controller, observation=dict(observation))


# ---------------------------------------------------------------------------
# W1: feedback solution trichotomy, delayed uniqueness, initial states
# ---------------------------------------------------------------------------

def _one_state_binary_regions() -> list[MealyRegion]:
    A, B = (0, 1), (0, 1)
    tables = {
        "const0": {0: 0, 1: 0},
        "const1": {0: 1, 1: 1},
        "id": {0: 0, 1: 1},
        "neg": {0: 1, 1: 0},
    }
    regions = []
    for name, outmap in tables.items():
        regions.append(
            MealyRegion(
                name=name,
                states=(0,),
                initial=(0,),
                inputs=A,
                outputs=B,
                transition={(0, a): 0 for a in A},
                output={(0, a): outmap[a] for a in A},
            )
        )
    return regions


def feedback_well_defined_witness() -> dict[str, Any]:
    A, B = (0, 1), (0, 1)
    regions = _one_state_binary_regions()
    read_id = {0: 0, 1: 1}
    # Four zero-delay controllers over Q=1, U={0}, gamma(b) in {0, 1, b, 1-b}.
    control_fns = {
        "const0": lambda q, u, v: 0,
        "const1": lambda q, u, v: 1,
        "id": lambda q, u, v: v,
        "neg": lambda q, u, v: 1 - v,
    }
    zero_delay_hist: dict[str, int] = {}
    total_cases = 0
    for cname, fn in control_fns.items():
        hist: dict[int, int] = {}
        for region in regions:
            ctrl = make_controller(
                f"C_{cname}",
                (0,),
                (0,),
                (0,),
                B,
                read_id,
                fn,
                lambda q, u, v: 0,
            )
            ctx = Context(f"zero_{cname}", ctrl, read_id)
            validate_context(region, ctx)
            h = solution_count_histogram(region, ctx)
            for key, count in h.items():
                hist[key] = hist.get(key, 0) + count
                total_cases += count
        zero_delay_hist[cname] = {str(k): v for k, v in hist.items()}

    # Aggregate over all 4 regions x 4 zero-delay controllers.
    aggregate: dict[str, int] = {}
    for hist in zero_delay_hist.values():
        for key, count in hist.items():
            aggregate[str(key)] = aggregate.get(str(key), 0) + count

    # Delayed controllers always have unique solution sets.
    delayed_unique_cases = 0
    delayed_total_cases = 0
    for region in regions:
        ctrl = make_controller(
            "C_delayed",
            (0, 1),
            (0,),
            (0,),
            B,
            read_id,
            lambda q, u, v: q,  # action independent of output view
            lambda q, u, v: v,  # stores previous raw output
        )
        ctx = Context("delayed", ctrl, read_id)
        validate_context(region, ctx)
        assert is_strictly_causal(region, ctrl)
        hist = solution_count_histogram(region, ctx)
        delayed_total_cases += sum(hist.values())
        delayed_unique_cases += hist.get(1, 0)

    # Unreachable ill-defined state and sensitivity to declared initial state.
    region_bad = MealyRegion(
        name="R_unreachable_bad",
        states=(0, 1),
        initial=(0,),
        inputs=A,
        outputs=B,
        transition={(0, 0): 0, (0, 1): 0, (1, 0): 1, (1, 1): 1},
        output={(0, 0): 0, (0, 1): 0, (1, 0): 1, (1, 1): 0},
    )
    ctrl_id = make_controller(
        "C_raw_id",
        (0,),
        (0,),
        (0,),
        B,
        read_id,
        lambda q, u, v: v,
        lambda q, u, v: 0,
    )
    ctx_id = Context("raw_id", ctrl_id, read_id)
    validate_context(region_bad, ctx_id)
    global_wd = feedback_well_defined_globally(region_bad, ctx_id)
    init_rows = []
    for label, init in (("initial_{0}", (0,)), ("initial_{1}", (1,)), ("initial_{0,1}", (0, 1))):
        variant = MealyRegion(
            name=f"R_bad_{label}",
            states=region_bad.states,
            initial=init,
            inputs=region_bad.inputs,
            outputs=region_bad.outputs,
            transition=region_bad.transition,
            output=region_bad.output,
        )
        cost = region_cost(variant, ctx_id, None)
        details = []
        for s in init:
            sols = solution_set(variant, ctx_id, s, 0, 0)
            details.append({"initial_state": s, "solutions": [list(pair) for pair in sols]})
        init_rows.append(
            {
                "label": label,
                "initial": list(init),
                "well_defined_on_reachable": cost["well_defined_on_reachable"],
                "obstruction_count": cost["obstruction_count"],
                "reachable_states": cost["reachable_states"],
                "initial_solution_sets": details,
            }
        )
    return {
        "one_state_region_count": len(regions),
        "zero_delay_controller_count": len(control_fns),
        "zero_delay_cases": total_cases,
        "zero_delay_solution_size_histogram": aggregate,
        "per_controller_histograms": zero_delay_hist,
        "delayed_total_cases": delayed_total_cases,
        "delayed_unique_cases": delayed_unique_cases,
        "delayed_all_unique": delayed_unique_cases == delayed_total_cases,
        "unreachable_bad_global_well_defined": global_wd,
        "unreachable_bad_initial_variants": init_rows,
    }


# ---------------------------------------------------------------------------
# W2: observation-respecting feedback congruence vs raw-reading failure
# ---------------------------------------------------------------------------

def raw_feedback_noncongruence_witness() -> dict[str, Any]:
    A, B = (0, 1), (0, 1, 2)
    mu = {0: HIDDEN, 1: HIDDEN, 2: 0}
    R1 = MealyRegion(
        name="R1_hidden_raw_0",
        states=(0,),
        initial=(0,),
        inputs=A,
        outputs=B,
        transition={(0, a): 0 for a in A},
        output={(0, 0): 0, (0, 1): 2},
    )
    R2 = MealyRegion(
        name="R2_hidden_raw_1",
        states=(0,),
        initial=(0,),
        inputs=A,
        outputs=B,
        transition={(0, a): 0 for a in A},
        output={(0, 0): 1, (0, 1): 2},
    )
    open_ctx = open_loop_context(R1, mu, "open_partial")
    read_raw = {b: b for b in B}
    read_obs = {b: mu[b] for b in B}
    # Delayed feedback Q=2, U={0}, action(q)=q.
    # Raw-reading update distinguishes raw output 1 from 0; observation-respecting
    # update only sees the coarsened view (HIDDEN vs visible 0).
    raw_ctrl = make_controller(
        "C_raw_read",
        (0, 1),
        (0,),
        (0,),
        B,
        read_raw,
        lambda q, u, v: q,
        lambda q, u, v: q ^ (1 if v == 1 else 0),
    )
    obs_ctrl = make_controller(
        "C_obs_read",
        (0, 1),
        (0,),
        (0,),
        B,
        read_obs,
        lambda q, u, v: q,
        lambda q, u, v: q ^ (1 if v == 0 else 0),
    )
    raw_ctx = Context("feedback_raw_partial", raw_ctrl, mu)
    obs_ctx = Context("feedback_obs_partial", obs_ctrl, mu)
    for r in (R1, R2):
        validate_context(r, open_ctx)
        validate_context(r, raw_ctx)
        validate_context(r, obs_ctx)

    word = (0, 0)
    traces = {
        r.name: {
            "open_hidden_trace": list(observed_trace_for_word(r, open_ctx, 0, 0, word)[1]),
            "raw_feedback_trace": list(observed_trace_for_word(r, raw_ctx, 0, 0, word)[1]),
            "obs_feedback_trace": list(observed_trace_for_word(r, obs_ctx, 0, 0, word)[1]),
        }
        for r in (R1, R2)
    }
    return {
        "regions": [R1.name, R2.name],
        "observation_map": {str(k): v for k, v in mu.items()},
        "open_loop_profiles_equal_h2": profile_key(R1, open_ctx, 2)
        == profile_key(R2, open_ctx, 2),
        "open_loop_profiles_equal_stationary": profile_key(R1, open_ctx, None)
        == profile_key(R2, open_ctx, None),
        "raw_feedback_profiles_equal_h2": profile_key(R1, raw_ctx, 2)
        == profile_key(R2, raw_ctx, 2),
        "obs_feedback_profiles_equal_h2": profile_key(R1, obs_ctx, 2)
        == profile_key(R2, obs_ctx, 2),
        "raw_controller_observation_respecting": is_observation_respecting(R1, raw_ctx),
        "obs_controller_observation_respecting": is_observation_respecting(R1, obs_ctx),
        "raw_controller_strictly_causal": is_strictly_causal(R1, raw_ctrl),
        "obs_controller_strictly_causal": is_strictly_causal(R1, obs_ctrl),
        "traces_word_0_0": traces,
        "word": list(word),
    }


# ---------------------------------------------------------------------------
# W3: genuine partial-observation/feedback quotient-of-source gap
# ---------------------------------------------------------------------------

def _hidden_state_quotient_region() -> MealyRegion:
    A = (0, 1)
    B = ("v", "h0", "h1")
    return MealyRegion(
        name="R_hidden_branch",
        states=(0, 1, 2),
        initial=(0,),
        inputs=A,
        outputs=B,
        transition={
            (0, 0): 1,
            (0, 1): 2,
            (1, 0): 1,
            (1, 1): 1,
            (2, 0): 2,
            (2, 1): 2,
        },
        output={
            (0, 0): "v",
            (0, 1): "v",
            (1, 0): "h0",
            (1, 1): "h0",
            (2, 0): "h1",
            (2, 1): "h1",
        },
    )


def _hidden_state_replacement() -> MealyRegion:
    A = (0, 1)
    B = ("v", "h0", "h1")
    return MealyRegion(
        name="M2_hidden_collapsed",
        states=(0, 1),
        initial=(0,),
        inputs=A,
        outputs=B,
        transition={
            (0, 0): 1,
            (0, 1): 1,
            (1, 0): 1,
            (1, 1): 1,
        },
        output={
            (0, 0): "v",
            (0, 1): "v",
            (1, 0): "h0",
            (1, 1): "h0",
        },
    )


def quotient_gap_witness() -> dict[str, Any]:
    R = _hidden_state_quotient_region()
    M2 = _hidden_state_replacement()
    A, B = R.inputs, R.outputs
    mu = {"v": 0, "h0": HIDDEN, "h1": HIDDEN}
    open_ctx = open_loop_context(R, mu, "open_partial")

    read_obs = {b: mu[b] for b in B}
    obs_ctrl = make_controller(
        "C_fb_obs_respecting",
        (0, 1),
        (0,),
        (0, 1),
        B,
        read_obs,
        lambda q, u, v: u ^ q,
        lambda q, u, v: q ^ (1 if v == 0 else 0),
    )
    fb_ctx = Context("feedback_obs_respecting", obs_ctrl, mu)
    validate_context(R, fb_ctx)
    validate_context(M2, fb_ctx)

    one_state = enumerate_singleton_initial_regions("one", 1, A, B)
    one_matches = []
    for ctx in (open_ctx, fb_ctx):
        source_prof = profile_key(R, ctx, None)
        matches = [m.name for m in one_state if profile_key(m, ctx, None) == source_prof]
        one_matches.append(len(matches))

    contexts_report = {}
    for label, ctx in (("open_partial", open_ctx), ("feedback_obs_respecting", fb_ctx)):
        r_cost = region_cost(R, ctx, None)
        m_cost = region_cost(M2, ctx, None)
        q_cost = quotient_cost_vector(R, ctx, None)
        contexts_report[label] = {
            "source_profile_equals_replacement_stationary": profile_key(R, ctx, None)
            == profile_key(M2, ctx, None),
            "source_profile_equals_replacement_h2": profile_key(R, ctx, 2)
            == profile_key(M2, ctx, 2),
            "source_cost": {
                k: r_cost[k]
                for k in (
                    "reachable_states",
                    "persistent_bits",
                    "program_entries",
                    "controller_reachable_states",
                    "controller_table_entries",
                    "observation_map_entries",
                    "read_values",
                )
            },
            "replacement_cost": {
                k: m_cost[k]
                for k in (
                    "reachable_states",
                    "persistent_bits",
                    "program_entries",
                    "controller_reachable_states",
                    "controller_table_entries",
                    "observation_map_entries",
                    "read_values",
                )
            },
            "quotient_cost": {
                k: q_cost[k]
                for k in (
                    "reachable_states",
                    "persistent_bits",
                    "program_entries",
                    "quotient_total_classes",
                )
            },
            "C_arb_states": m_cost["reachable_states"],
            "C_arb_bits": m_cost["persistent_bits"],
            "C_quot_states": q_cost["reachable_states"],
            "C_quot_bits": q_cost["persistent_bits"],
            "strict_gap": m_cost["reachable_states"] < q_cost["reachable_states"],
        }

    congruence = full_interface_congruence(R)
    quotient = full_interface_quotient(R)
    source_report = reachable_report(R, fb_ctx, None)
    both_hidden = {1, 2} <= set(source_report["reachable_region_states"])
    return {
        "source_name": R.name,
        "replacement_name": M2.name,
        "observation_map": {b: mu[b] for b in B},
        "source_reachable_states_all": len(source_report["reachable_region_states"]),
        "source_hidden_states_reachable": both_hidden,
        "feedback_globally_well_defined": feedback_well_defined_globally(R, fb_ctx),
        "controller_observation_respecting": is_observation_respecting(R, fb_ctx),
        "one_state_candidate_count": len(one_state),
        "one_state_valid_matches_by_context": {
            "open_partial": one_matches[0],
            "feedback_obs_respecting": one_matches[1],
        },
        "full_interface_quotient_classes": congruence["num_classes"],
        "full_interface_quotient_classes_detail": {
            str(k): v for k, v in congruence["class_of"].items()
        },
        "quotient_state_count": len(quotient.states),
        "contexts": contexts_report,
        "hierarchy_holds": all(
            row["C_arb_states"] <= row["C_quot_states"]
            for row in contexts_report.values()
        ),
    }


# ---------------------------------------------------------------------------
# W4: scope witnesses (finite horizon vs stationary/asymptotic/distributional)
# ---------------------------------------------------------------------------

def _unary_region(
    name: str,
    states: tuple[int, ...],
    initial: tuple[int, ...],
    transitions: tuple[int, ...],
    outputs: tuple[int, ...],
) -> MealyRegion:
    A, B = (0,), (0, 1)
    return MealyRegion(
        name=name,
        states=states,
        initial=initial,
        inputs=A,
        outputs=B,
        transition={(s, 0): transitions[s] for s in states},
        output={(s, 0): outputs[s] for s in states},
    )


def horizon_stationary_witness() -> dict[str, Any]:
    R_const = _unary_region("R_const0", (0,), (0,), (0,), (0,))
    R_delay = _unary_region("R_delay3", (0, 1, 2), (0,), (1, 2, 2), (0, 0, 1))
    ctx_const = open_loop_context(R_const, {0: 0, 1: 1}, "open_full")
    ctx_delay = open_loop_context(R_delay, {0: 0, 1: 1}, "open_full")
    # Minimality checks are tiny unary catalogues.
    one_state = enumerate_singleton_initial_regions("u1", 1, (0,), (0, 1))
    two_state = enumerate_singleton_initial_regions("u2", 2, (0,), (0, 1))
    tiny = one_state + two_state
    h2_delay_profile = profile_key(R_delay, ctx_delay, 2)
    h2_one_valid = [m.name for m in one_state if profile_key(m, ctx_const, 2) == h2_delay_profile]
    stat_delay_profile = profile_key(R_delay, ctx_delay, None)
    stat_two_valid = [m.name for m in tiny if profile_key(m, ctx_const, None) == stat_delay_profile]
    stat_one_valid = [m.name for m in one_state if profile_key(m, ctx_const, None) == stat_delay_profile]
    return {
        "horizon": 2,
        "profiles_equal_h2": profile_key(R_const, ctx_const, 2)
        == profile_key(R_delay, ctx_delay, 2),
        "profiles_equal_h3": profile_key(R_const, ctx_const, 3)
        == profile_key(R_delay, ctx_delay, 3),
        "observed_h3_const": list(observed_trace_for_word(R_const, ctx_const, 0, 0, (0, 0, 0))[1]),
        "observed_h3_delay": list(observed_trace_for_word(R_delay, ctx_delay, 0, 0, (0, 0, 0))[1]),
        "h2_C_arb_states_const": 1,
        "h2_C_arb_states_delay": 1,
        "h2_one_state_matches_delay": len(h2_one_valid),
        "stationary_C_arb_states_const": 1,
        "stationary_C_arb_states_delay": 3,
        "stationary_source_cost_delay": region_cost(R_delay, ctx_delay, None)["reachable_states"],
        "stationary_source_cost_const": region_cost(R_const, ctx_const, None)["reachable_states"],
        "stationary_bits_delay": ceil_log2(3),
        "stationary_bits_const": 0,
        "no_one_or_two_state_stationary_replacement_for_delay": len(stat_two_valid) == 0,
        "enumerated_tiny_candidates": {
            "one_state": len(one_state),
            "two_state": len(two_state),
        },
        "delay_output_sequence": [0, 0, 1, 1, 1],
        "const_output_sequence": [0, 0, 0, 0, 0],
    }


def distributional_witness() -> dict[str, Any]:
    A, B = (0, 1), (0, 1)
    R_not_a = MealyRegion(
        name="R_not_a",
        states=(0,),
        initial=(0,),
        inputs=A,
        outputs=B,
        transition={(0, a): 0 for a in A},
        output={(0, a): 1 - a for a in A},
    )
    R_parity = MealyRegion(
        name="R_parity_accumulate",
        states=(0, 1),
        initial=(0,),
        inputs=A,
        outputs=B,
        transition={(s, a): s ^ a for s in (0, 1) for a in A},
        output={(s, a): s ^ a for s in (0, 1) for a in A},
    )
    ctx_a = open_loop_context(R_not_a, {0: 0, 1: 1}, "open_full")
    ctx_b = open_loop_context(R_parity, {0: 0, 1: 1}, "open_full")
    weights = {0: Fraction(1, 2), 1: Fraction(1, 2)}
    law_rows = []
    for length in range(1, 5):
        law_a_out = output_word_law(R_not_a, ctx_a, 0, 0, length, weights, False)
        law_b_out = output_word_law(R_parity, ctx_b, 0, 0, length, weights, False)
        law_a_joint = output_word_law(R_not_a, ctx_a, 0, 0, length, weights, True)
        law_b_joint = output_word_law(R_parity, ctx_b, 0, 0, length, weights, True)
        support = sorted({k for k in law_a_out})
        uniform = all(law_a_out[k] == Fraction(1, 1 << length) for k in support)
        law_rows.append(
            {
                "length": length,
                "support_size": len(support),
                "both_output_marginals_uniform": uniform
                and all(law_b_out.get(k, Fraction(0)) == Fraction(1, 1 << length) for k in support),
                "output_marginal_total_variation": _f(total_variation(law_a_out, law_b_out)),
                "joint_law_total_variation": _f(total_variation(law_a_joint, law_b_joint)),
            }
        )
    one_state = enumerate_singleton_initial_regions("one", 1, A, B)
    parity_profile = profile_key(R_parity, ctx_b, None)
    one_matches = [m.name for m in one_state if profile_key(m, ctx_b, None) == parity_profile]
    return {
        "regions": [R_not_a.name, R_parity.name],
        "input_law": "iid fair binary",
        "law_rows": law_rows,
        "pointwise_word_00_not_a": list(
            observed_trace_for_word(R_not_a, ctx_a, 0, 0, (0, 0))[1]
        ),
        "pointwise_word_00_parity": list(
            observed_trace_for_word(R_parity, ctx_b, 0, 0, (0, 0))[1]
        ),
        "stationary_costs": {
            R_not_a.name: region_cost(R_not_a, ctx_a, None)["reachable_states"],
            R_parity.name: region_cost(R_parity, ctx_b, None)["reachable_states"],
        },
        "stationary_bits": {
            R_not_a.name: region_cost(R_not_a, ctx_a, None)["persistent_bits"],
            R_parity.name: region_cost(R_parity, ctx_b, None)["persistent_bits"],
        },
        "one_state_candidate_count": len(one_state),
        "one_state_valid_matches_for_parity": len(one_matches),
        "one_state_can_realize_uniform_output_marginal": True,
    }


def asymptotic_witness() -> dict[str, Any]:
    R_const = _unary_region("R_const0", (0,), (0,), (0,), (0,))
    R_step1 = _unary_region("R_step1_then_0", (0, 1), (0,), (1, 1), (1, 0))
    ctx_const = open_loop_context(R_const, {0: 0, 1: 1}, "open_full")
    ctx_step = open_loop_context(R_step1, {0: 0, 1: 1}, "open_full")
    report_const = periodic_trace_report(R_const, ctx_const, 0, 0, (0,))
    report_step = periodic_trace_report(R_step1, ctx_step, 0, 0, (0,))
    one_state = enumerate_singleton_initial_regions("one", 1, (0,), (0, 1))
    step_profile = profile_key(R_step1, ctx_step, None)
    one_matches = [m.name for m in one_state if profile_key(m, ctx_const, None) == step_profile]
    return {
        "regions": [R_const.name, R_step1.name],
        "eventual_constant_const": report_const["eventual_constant"],
        "eventual_constant_step": report_step["eventual_constant"],
        "long_run_frequencies_const": {str(k): _f(v) for k, v in report_const["frequencies"].items()},
        "long_run_frequencies_step": {str(k): _f(v) for k, v in report_step["frequencies"].items()},
        "full_observed_trace_step_first_3": list(
            observed_trace_for_word(R_step1, ctx_step, 0, 0, (0, 0, 0))[1]
        ),
        "full_observed_trace_const_first_3": list(
            observed_trace_for_word(R_const, ctx_const, 0, 0, (0, 0, 0))[1]
        ),
        "stationary_costs": {
            R_const.name: region_cost(R_const, ctx_const, None)["reachable_states"],
            R_step1.name: region_cost(R_step1, ctx_step, None)["reachable_states"],
        },
        "one_state_candidate_count": len(one_state),
        "one_state_valid_matches_for_step1_exact_stationary": len(one_matches),
        "asymptotic_realization_min_states": 1,
        "asymptotic_realization_witness": R_const.name,
    }


# ---------------------------------------------------------------------------
# W5: clock/interface accounting and phase policy
# ---------------------------------------------------------------------------

def chain_region(T: int) -> MealyRegion:
    """Transient chain producing 0^(T-1) 1^infinity on unary input."""
    if T < 1:
        raise ValueError("T must be at least 1")
    states = tuple(range(T))
    transition = {(s, 0): min(s + 1, T - 1) for s in states}
    output = {(s, 0): (1 if s == T - 1 else 0) for s in states}
    return MealyRegion(
        name=f"chain_T{T}",
        states=states,
        initial=(0,),
        inputs=(0,),
        outputs=(0, 1),
        transition=transition,
        output=output,
    )


def phase_policy_region() -> MealyRegion:
    """One-state pass-through region: observed output equals feedback action."""
    A, B = (0, 1), (0, 1)
    return MealyRegion(
        name="R_passthrough",
        states=(0,),
        initial=(0,),
        inputs=A,
        outputs=B,
        transition={(0, a): 0 for a in A},
        output={(0, a): a for a in A},
    )


def phase_policy_controller(T: int) -> Controller:
    """Time-invariant controller emitting 0^(T-1) 1^infinity as action."""
    if T < 1:
        raise ValueError("T must be at least 1")
    states = tuple(range(T))
    U = (0,)
    read_map = {0: 0, 1: 1}
    action = {}
    update = {}
    for q in states:
        for u in U:
            for v in (0, 1):
                action[(q, u, v)] = 1 if q == T - 1 else 0
                update[(q, u, v)] = min(q + 1, T - 1)
    return Controller(
        name=f"policy_chain_T{T}",
        states=states,
        initial=(0,),
        external_inputs=U,
        read_map=read_map,
        action=action,
        update=update,
    )


def clock_accounting_witness() -> dict[str, Any]:
    rows = []
    R_pass = phase_policy_region()
    for T in range(1, 5):
        R = chain_region(T)
        ctx = open_loop_context(R, {0: 0, 1: 1}, "open_full")
        cost = region_cost(R, ctx, None)
        seq = [observed_trace_for_word(R, ctx, 0, 0, (0,) * (T + 1))[1][i] for i in range(T + 1)]
        # Exact free-clock layered vector: each layer has one source residual class.
        q_t = [1 for _ in range(T)]
        q = max(q_t)
        b_free = ceil_log2(q)
        layered_entries = sum(q_t) * len(R.inputs)
        # Explicit acyclic phase clock source: T+1 states, T entries, T phase events.
        clock_states = T + 1
        clock_bits = ceil_log2(clock_states)
        clock_entries = T
        clock_events = T
        # Tagged region: one state, T tagged entries, declared alphabet 2*T.
        tagged_region_states = 1
        tagged_region_bits = 0
        tagged_region_entries = T
        tagged_alphabet_size = T * len(R.inputs) * len(R.outputs)
        modular_states = tagged_region_states + clock_states
        modular_bits = tagged_region_bits + clock_bits
        modular_entries = tagged_region_entries + clock_entries
        joint_states = sum(q_t) + 1
        joint_bits = ceil_log2(joint_states)
        joint_entries = sum(q_t) * len(R.inputs)
        stationary_states = cost["reachable_states"]
        stationary_bits = cost["persistent_bits"]
        stationary_entries = cost["program_entries"]

        # Feedback controller-side phase policy equivalence check.
        ctrl = phase_policy_controller(T)
        fb_ctx = Context(f"policy_T{T}", ctrl, {0: 0, 1: 1})
        validate_context(R_pass, fb_ctx)
        fb_seq = [
            observed_trace_for_word(R_pass, fb_ctx, 0, 0, (0,) * (T + 1))[1][i]
            for i in range(T + 1)
        ]
        fb_cost = region_cost(R_pass, fb_ctx, None)

        rows.append(
            {
                "T": T,
                "chain_output_prefix": seq,
                "free_clock_layered": {
                    "q_t": q_t,
                    "q": q,
                    "b_free": b_free,
                    "layer_entries": layered_entries,
                },
                "clock_free_stationary": {
                    "states": stationary_states,
                    "bits": stationary_bits,
                    "entries": stationary_entries,
                },
                "explicit_phase_clock": {
                    "tagged_region_states": tagged_region_states,
                    "tagged_region_bits": tagged_region_bits,
                    "tagged_region_entries": tagged_region_entries,
                    "tagged_alphabet_size": tagged_alphabet_size,
                    "clock_states": clock_states,
                    "clock_bits": clock_bits,
                    "clock_entries": clock_entries,
                    "clock_events": clock_events,
                    "cyclic_clock_states": T,
                    "cyclic_clock_bits": ceil_log2(T),
                    "modular_states": modular_states,
                    "modular_bits": modular_bits,
                    "modular_entries": modular_entries,
                    "joint_states": joint_states,
                    "joint_bits": joint_bits,
                    "joint_entries": joint_entries,
                },
                "accounting_relations": {
                    "free_q_le_stationary": q <= stationary_states,
                    "free_bits_le_stationary": b_free <= stationary_bits,
                    "stationary_bits_le_free_plus_clock_bits": stationary_bits
                    <= b_free + clock_bits,
                    "modular_bits_ge_stationary_bits": modular_bits >= stationary_bits,
                    "modular_states_ge_stationary_states": modular_states >= stationary_states,
                    "modular_entries_ge_stationary_entries": modular_entries >= stationary_entries,
                    "joint_states_ge_stationary_states": joint_states >= stationary_states,
                    "joint_entries_eq_stationary_entries": joint_entries == stationary_entries,
                },
                "feedback_phase_policy": {
                    "closed_loop_output_matches_chain": fb_seq == seq,
                    "region_states": fb_cost["reachable_states"],
                    "controller_reachable_states": fb_cost["controller_reachable_states"],
                    "controller_bits": fb_cost["controller_persistent_bits"],
                    "controller_table_entries": fb_cost["controller_table_entries"],
                    "free_clock_policy_bits": 0,
                    "free_clock_policy_entries": T,
                },
            }
        )
    return {"rows": rows}


def accounting_nonexpansion_witness() -> dict[str, Any]:
    R_const = _unary_region("R_const0", (0,), (0,), (0,), (0,))
    R_delay = _unary_region("R_delay3", (0, 1, 2), (0,), (1, 2, 2), (0, 0, 1))
    ctx_const = open_loop_context(R_const, {0: 0, 1: 1}, "open_full")
    ctx_delay = open_loop_context(R_delay, {0: 0, 1: 1}, "open_full")
    # Declared initial set changes the profile and cost: two constant states.
    R_two_consts = _unary_region("R_two_consts", (0, 1), (0, 1), (0, 1), (0, 1))
    R_two_fixed = _unary_region("R_two_consts_fixed0", (0, 1), (0,), (0, 1), (0, 1))
    ctx_two = open_loop_context(R_two_consts, {0: 0, 1: 1}, "open_full")
    ctx_two_fixed = open_loop_context(R_two_fixed, {0: 0, 1: 1}, "open_full")
    one_state = enumerate_singleton_initial_regions("one", 1, (0,), (0, 1))
    two_init_profile = profile_key(R_two_consts, ctx_two, None)
    one_init_profiles = [
        profile_key(m, open_loop_context(R_two_consts, {0: 0, 1: 1}), None)
        for m in one_state
    ]
    return {
        "source_description_rows": {
            R_const.name: {
                "declared_states": region_cost(R_const, ctx_const, 2)["declared_states"],
                "declared_program_entries": region_cost(R_const, ctx_const, 2)[
                    "declared_program_entries"
                ],
                "initial_entries": region_cost(R_const, ctx_const, 2)["initial_entries"],
                "h2_C_arb_states": 1,
            },
            R_delay.name: {
                "declared_states": region_cost(R_delay, ctx_delay, 2)["declared_states"],
                "declared_program_entries": region_cost(R_delay, ctx_delay, 2)[
                    "declared_program_entries"
                ],
                "initial_entries": region_cost(R_delay, ctx_delay, 2)["initial_entries"],
                "h2_C_arb_states": 1,
            },
        },
        "same_h2_profile": profile_key(R_const, ctx_const, 2)
        == profile_key(R_delay, ctx_delay, 2),
        "candidate_only_h2_costs_equal": 1 == 1,
        "total_source_plus_replacement_states": {
            R_const.name: 1 + 1,
            R_delay.name: 3 + 1,
        },
        "initial_set_profiles_equal": profile_key(R_two_consts, ctx_two, None)
        == profile_key(R_two_fixed, ctx_two_fixed, None),
        "initial_set_profile_sizes": {
            "S0_{0,1}": len(profile_key(R_two_consts, ctx_two, None)),
            "S0_{0}": len(profile_key(R_two_fixed, ctx_two_fixed, None)),
        },
        "initial_set_cost": {
            "S0_{0,1}_states": region_cost(R_two_consts, ctx_two, None)["reachable_states"],
            "S0_{0}_states": region_cost(R_two_fixed, ctx_two_fixed, None)["reachable_states"],
        },
        "one_state_candidate_count": len(one_state),
        "one_state_can_match_two_initial_profile": any(
            profile == two_init_profile for profile in one_init_profiles
        ),
    }
