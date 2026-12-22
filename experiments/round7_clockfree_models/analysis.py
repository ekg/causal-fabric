"""Experiment analysis for Round 7 lane 2 (exact finite comparisons)."""

from __future__ import annotations

from itertools import product
from typing import Any, Hashable, Sequence

from experiments.round6_invariant.core import minimum_stationary_states
from experiments.round6_invariant.witnesses import (
    bit_equal_state_gap_witness,
    branch_hidden_phase,
    chain_family,
    product_phase_family,
    single_input_three_state_witness,
    split_residual_q_achieved,
    toggle_two_phase,
)
from experiments.contextual_ca.core import block_step, ring_observation, ring_step_global, trace_label
from experiments.contextual_theory.model import MealyMachine
from experiments.round7_clockfree_models.core import (
    InterfaceTransducer,
    InteractionEnvironment,
    cascade,
    check_composition_traces,
    clock_port_report,
    clockfree_to_mealy,
    constant_clock_word,
    cost_report,
    environment_quiescent_states,
    feedback,
    from_mealy,
    layered_baseline_report,
    make_interface_transducer,
    minimize_clocked,
    phase_clock_word,
    quiescent_states,
    recover_layered_with_phase_clock,
    restricted_growth_words,
    verify_clocked_equivalence,
    verify_feedback_trace,
)
from experiments.round7_clockfree_models.witnesses import open_ca_block


def summarize_layered(report: dict[str, Any]) -> dict[str, Any]:
    return {
        "class_counts": report["class_counts"],
        "nonterminal_class_counts": report["nonterminal_class_counts"],
        "max_classes": report["max_classes"],
        "persistent_bits": report["persistent_bits"],
        "layered_table_states": report["layered_table_states"],
        "layered_program_entries": report["layered_program_entries"],
        "layered_program_bits_uniform": report["layered_program_bits_uniform"],
        "layered_program_bits_per_layer": report["layered_program_bits_per_layer"],
        "free_clock_info_bits": 0,
        "hidden_phase_symbol_bits_if_charged": report[
            "hidden_phase_symbol_bits_if_charged"
        ],
        "hidden_phase_stream_bits_if_charged": report[
            "hidden_phase_stream_bits_if_charged"
        ],
    }


def summarize_clocked(result: dict[str, Any]) -> dict[str, Any]:
    cost = result["cost"]
    return {
        "clock_word": result["clock_word"],
        "clock_inputs": result["clock_inputs"],
        "clock_alphabet_size": result["clock"]["clock_alphabet_size"],
        "clock_symbol_info_bits": result["clock"]["clock_symbol_info_bits"],
        "clock_stream_info_bits": result["clock"]["clock_stream_info_bits"],
        "phase_generator": result["clock"]["phase_generator"],
        "min_state_count": result["min_state_count"],
        "state_bits": result["state_bits"],
        "used_program_entries": result["used_program_entries"],
        "program_bits": result["program_bits"],
        "full_table_entries": result["full_table_entries"],
        "full_table_program_bits": cost["full_table_program_bits"],
        "states_lower_bound": result.get("states_lower_bound"),
        "entries_lower_bound": result.get("entries_lower_bound"),
        "state_lower_bound_met": result.get("state_lower_bound_met"),
        "entries_lower_bound_met": result.get("entries_lower_bound_met"),
        "search_complete": result["search_complete"],
        "search_nodes": result["search_nodes"],
        "verification_valid": (
            result["verification"]["valid"]
            if result.get("verification") is not None
            else None
        ),
        "reachable_state_count": result["cost"]["reachable_states"],
        "quiescent_state_count": len(result["cost"]["quiescent_states"]),
    }


def scan_protocols(
    source: InterfaceTransducer,
    horizon: int,
    *,
    selected_words: Sequence[Sequence[int]] | None = None,
    max_nodes: int = 500_000,
) -> dict[str, Any]:
    """Run the exact clocked minimizer over canonical clock words."""
    if selected_words is None:
        words = restricted_growth_words(horizon)
        exhaustive = True
    else:
        words = [tuple(w) for w in selected_words]
        exhaustive = False
    records = []
    complete_all = True
    for word in words:
        result = minimize_clocked(
            source, horizon, word, optimize_entries=True, max_nodes=max_nodes
        )
        if not result["search_complete"]:
            complete_all = False
        records.append(
            {
                "word": list(word),
                "alphabet_size": len(set(word)),
                "clock_symbol_info_bits": result["clock"]["clock_symbol_info_bits"],
                "clock_stream_info_bits": result["clock"]["clock_stream_info_bits"],
                "min_state_count": result["min_state_count"],
                "state_bits": result["state_bits"],
                "used_program_entries": result["used_program_entries"],
                "program_bits": result["program_bits"],
                "entries_lower_bound": result["entries_lower_bound"],
                "entries_lower_bound_met": result["entries_lower_bound_met"],
                "state_lower_bound_met": result["state_lower_bound_met"],
                "verification_valid": result["verification"]["valid"],
                "search_nodes": result["search_nodes"],
            }
        )
    # Pareto summary by state count: minimal entries and minimal program bits.
    by_states: dict[int, dict[str, Any]] = {}
    for rec in records:
        k = rec["min_state_count"]
        if k not in by_states or rec["used_program_entries"] < by_states[k][
            "used_program_entries"
        ]:
            by_states[k] = rec
    best_state_count = min(records, key=lambda r: (r["min_state_count"], r["used_program_entries"], r["alphabet_size"]))
    best_entries = min(records, key=lambda r: (r["used_program_entries"], r["min_state_count"], r["alphabet_size"]))
    best_program_bits = min(records, key=lambda r: (r["program_bits"], r["min_state_count"], r["alphabet_size"]))
    return {
        "exhaustive_over_canonical_words": exhaustive,
        "protocols_checked": len(records),
        "all_searches_complete": complete_all,
        "best_min_state_count": best_state_count["min_state_count"],
        "best_state_protocol": best_state_count,
        "best_used_entries": best_entries["used_program_entries"],
        "best_entries_protocol": best_entries,
        "best_program_bits": best_program_bits["program_bits"],
        "best_program_bits_protocol": best_program_bits,
        "pareto_by_state_count": {
            str(k): v for k, v in sorted(by_states.items())
        },
        "records": records,
    }


def analyze_witness(
    source: InterfaceTransducer,
    horizon: int,
    *,
    protocol_words: Sequence[Sequence[int]] | None = None,
    max_nodes: int = 500_000,
    include_records: bool = True,
) -> dict[str, Any]:
    mealy = clockfree_to_mealy(source)
    layered = layered_baseline_report(mealy, horizon)
    constant = minimize_clocked(
        source,
        horizon,
        constant_clock_word(horizon),
        optimize_entries=True,
        max_nodes=max_nodes,
    )
    phase = minimize_clocked(
        source,
        horizon,
        phase_clock_word(horizon),
        optimize_entries=True,
        max_nodes=max_nodes,
    )
    r6 = minimum_stationary_states(mealy, horizon, certificate=False)
    direct_recovery = recover_layered_with_phase_clock(mealy, horizon)
    protocol_scan = scan_protocols(
        source,
        horizon,
        selected_words=protocol_words,
        max_nodes=max_nodes,
    )
    if not include_records:
        protocol_scan = {k: v for k, v in protocol_scan.items() if k != "records"}
    quiescent = [repr(s) for s in quiescent_states(source)]
    result = {
        "horizon": horizon,
        "source_states": len(source.states),
        "data_input_count": len(source.data_inputs),
        "clock_input_count": len(source.clock_inputs),
        "output_count": len(source.outputs),
        "quiescent_states": quiescent,
        "layered": summarize_layered(layered),
        "no_clock_constant": summarize_clocked(constant),
        "explicit_phase_clock": summarize_clocked(phase),
        "round6_cross_check": {
            "round6_min_stationary_states": r6["min_stationary_states"],
            "round6_free_bits": r6["free_bits"],
            "round6_stat_bits": r6["stationary_bits"],
            "constant_matches_round6": (
                constant["min_state_count"] == r6["min_stationary_states"]
            ),
            "layered_matches_round6": (
                layered["max_classes"] == r6["max_classes"]
                and layered["persistent_bits"] == r6["free_bits"]
                and layered["class_counts"] == r6["class_counts"]
            ),
        },
        "recovery_checks": {
            "phase_state_count_equals_free_max_classes": (
                phase["min_state_count"] == layered["max_classes"]
            ),
            "phase_entries_equal_layered_entries": (
                phase["used_program_entries"] == layered["layered_program_entries"]
            ),
            "phase_state_bits_equal_free_bits": (
                phase["state_bits"] == layered["persistent_bits"]
            ),
            "full_table_entries_equals_q_A_T": (
                phase["full_table_entries"]
                == phase["min_state_count"]
                * len(source.data_inputs)
                * horizon
            ),
            "direct_recovery_valid": direct_recovery["verification"]["valid"],
            "direct_recovery_state_equals_q": direct_recovery[
                "recovery_state_equals_q"
            ],
            "direct_recovery_entries_equal_layered": direct_recovery[
                "recovery_entries_equal_layered"
            ],
            "direct_recovery_matches_solver_costs": (
                direct_recovery["state_bits"] == phase["state_bits"]
                and direct_recovery["used_program_entries"]
                == phase["used_program_entries"]
            ),
        },
        "protocol_scan": protocol_scan,
    }
    return result


# ---------------------------------------------------------------------------
# Bounded CA-block scans
# ---------------------------------------------------------------------------

def scan_open_ca_blocks() -> dict[str, Any]:
    """Bounded scan: all 256 rules, w=1 (T=2,3,4) and w=2 (T=2,3), obs modes, 2 initial sets.

    For each declaration the layered profile and minimum time-invariant state
    count are computed by the Round-6 exact solver.  Every gap declaration is
    additionally passed through the exact explicit-phase-clock minimizer to
    check recovery (state count = q, entries = layered entries).
    """
    modes = ("pair", "left", "right", "parity", "none")
    initial_modes = ((0,), (0, 1))
    declarations = 0
    gap_rows: list[dict[str, Any]] = []
    first_by_key: dict[str, dict[str, Any]] = {}
    distribution: dict[str, int] = {}
    recovery_checks = {
        "gap_rows_checked": 0,
        "phase_state_count_equals_q": 0,
        "phase_entries_equal_layered": 0,
        "phase_verification_valid": 0,
        "phase_state_bits_lt_constant": 0,
        "phase_program_bits_lt_constant": 0,
    }
    for width in (1, 2):
        states = tuple(range(1 << width))
        inputs = (0, 1, 2, 3)
        horizons = (2, 3, 4) if width == 1 else (2, 3)
        for observation in modes:
            outputs = tuple(sorted({trace_label(x, width, observation) for x in states}))
            for initial in initial_modes:
                for T in horizons:
                    for rule in range(256):
                        declarations += 1
                        transition = {
                            (x, b): block_step(rule, width, x, b)
                            for x in states
                            for b in inputs
                        }
                        output = {
                            (x, b): trace_label(x, width, observation)
                            for x in states
                            for b in inputs
                        }
                        mealy = MealyMachine(
                            name=f"scan_open_r{rule}_w{width}_{observation}",
                            states=states,
                            inputs=inputs,
                            outputs=outputs,
                            transition=transition,
                            output=output,
                            initial=initial,
                        )
                        report = minimum_stationary_states(
                            mealy, T, certificate=False
                        )
                        key = (
                            f"q={report['max_classes']},N={report['min_stationary_states']},"
                            f"b_free={report['free_bits']},b_stat={report['stationary_bits']}"
                        )
                        distribution[key] = distribution.get(key, 0) + 1
                        if report["min_stationary_states"] > report["max_classes"]:
                            layered_entries = sum(
                                report["class_counts"][t] * len(inputs)
                                for t in range(T)
                            )
                            phase_word = tuple(range(T))
                            source = from_mealy(mealy)
                            phase = minimize_clocked(
                                source,
                                T,
                                phase_word,
                                verify=True,
                                max_nodes=200_000,
                            )
                            recovery_checks["gap_rows_checked"] += 1
                            if phase["min_state_count"] == report["max_classes"]:
                                recovery_checks["phase_state_count_equals_q"] += 1
                            if phase["used_program_entries"] == layered_entries:
                                recovery_checks["phase_entries_equal_layered"] += 1
                            if phase["verification"]["valid"]:
                                recovery_checks["phase_verification_valid"] += 1
                            const = minimize_clocked(
                                source,
                                T,
                                constant_clock_word(T),
                                verify=False,
                                max_nodes=200_000,
                            )
                            if phase["state_bits"] < const["state_bits"]:
                                recovery_checks["phase_state_bits_lt_constant"] += 1
                            if phase["program_bits"] < const["program_bits"]:
                                recovery_checks["phase_program_bits_lt_constant"] += 1
                            row = {
                                "rule": rule,
                                "width": width,
                                "observation": observation,
                                "initial": list(initial),
                                "horizon": T,
                                "class_counts": report["class_counts"],
                                "q": report["max_classes"],
                                "N": report["min_stationary_states"],
                                "b_free": report["free_bits"],
                                "b_stat": report["stationary_bits"],
                                "bit_gap": report["bit_gap"],
                                "state_gap": report["state_gap"],
                                "layered_entries": layered_entries,
                                "phase_entries": phase["used_program_entries"],
                                "phase_state_bits": phase["state_bits"],
                                "constant_state_bits": const["state_bits"],
                            }
                            gap_rows.append(row)
                            first_key = (
                                f"w={width},obs={observation},T={T},"
                                f"b_free={report['free_bits']},b_stat={report['stationary_bits']},"
                                f"q={report['max_classes']},N={report['min_stationary_states']}"
                            )
                            if first_key not in first_by_key:
                                first_by_key[first_key] = row
    return {
        "declarations": declarations,
        "gap_count": len(gap_rows),
        "max_bit_gap": max((r["bit_gap"] for r in gap_rows), default=0),
        "max_state_gap": max((r["state_gap"] for r in gap_rows), default=0),
        "distribution_q_N_bits": dict(sorted(distribution.items())),
        "first_witness_by_key": dict(sorted(first_by_key.items())),
        "phase_recovery_checks": recovery_checks,
    }


def scan_ring_ca_blocks() -> dict[str, Any]:
    """Bounded autonomous ring scan: N=1,2, all 256 rules, T=2,3, obs modes."""
    modes = ("full", "parity", "site0", "ends", "none")
    declarations = 0
    gap_rows = []
    distribution: dict[str, int] = {}
    for size in (1, 2):
        states = tuple(range(1 << size))
        positions = set(range(size))
        for observation in modes:
            outputs = tuple(
                sorted({ring_observation(x, size, observation) for x in states})
            )
            for T in (2, 3):
                for rule in range(256):
                    declarations += 1
                    rules = [rule] * size
                    transition = {
                        (x, 0): ring_step_global(x, size, rules, positions)
                        for x in states
                    }
                    output = {
                        (x, 0): ring_observation(x, size, observation)
                        for x in states
                    }
                    mealy = MealyMachine(
                        name=f"scan_ring_r{rule}_N{size}_{observation}",
                        states=states,
                        inputs=(0,),
                        outputs=outputs,
                        transition=transition,
                        output=output,
                        initial=states,
                    )
                    report = minimum_stationary_states(mealy, T, certificate=False)
                    key = (
                        f"q={report['max_classes']},N={report['min_stationary_states']},"
                        f"b_free={report['free_bits']},b_stat={report['stationary_bits']}"
                    )
                    distribution[key] = distribution.get(key, 0) + 1
                    if report["min_stationary_states"] > report["max_classes"]:
                        gap_rows.append(
                            {
                                "rule": rule,
                                "size": size,
                                "observation": observation,
                                "horizon": T,
                                "class_counts": report["class_counts"],
                                "q": report["max_classes"],
                                "N": report["min_stationary_states"],
                                "bit_gap": report["bit_gap"],
                                "state_gap": report["state_gap"],
                            }
                        )
    return {
        "declarations": declarations,
        "gap_count": len(gap_rows),
        "max_bit_gap": max((r["bit_gap"] for r in gap_rows), default=0),
        "max_state_gap": max((r["state_gap"] for r in gap_rows), default=0),
        "distribution_q_N_bits": dict(sorted(distribution.items())),
        "gap_rows": gap_rows[:20],
    }


# ---------------------------------------------------------------------------
# Composition / feedback / quiescence reports
# ---------------------------------------------------------------------------

def _right_quiescent_converter() -> InterfaceTransducer:
    """Two-state converter over data inputs (0,1) with quiescent state 1."""
    transition = {}
    output = {}
    for s in (0, 1):
        for a in (0, 1):
            transition[(s, a, 0)] = 1
            output[(s, a, 0)] = 0 if s == 0 else 1
    return make_interface_transducer(
        name="right_converter",
        states=(0, 1),
        data_inputs=(0, 1),
        clock_inputs=(0,),
        outputs=(0, 1),
        transition=transition,
        output=output,
        initial=(0,),
        quiescent=(1,),
    )


def composition_report() -> dict[str, Any]:
    left_chain2 = from_mealy(chain_family(2), name="chain2_left")
    left_branch = from_mealy(branch_hidden_phase(), name="branch_left")
    right = _right_quiescent_converter()
    cases = []
    for name, left, horizon in (
        ("chain2_to_converter", left_chain2, 3),
        ("branch_to_converter", left_branch, 2),
    ):
        check = check_composition_traces(
            left, right, constant_clock_word(horizon), horizon
        )
        comp = cascade(left, right)
        comp_layered = layered_baseline_report(
            clockfree_to_mealy(comp, name=f"{name}_composition"), horizon
        )
        comp_cost = cost_report(comp, constant_clock_word(horizon), horizon)
        cases.append(
            {
                "name": name,
                "horizon": horizon,
                **check,
                "composition_quiescent_states": [
                    repr(s) for s in quiescent_states(comp)
                ],
                "composition_layered": summarize_layered(comp_layered),
                "composition_no_clock": {
                    "state_count": comp_cost["reachable_states"],
                    "state_bits": comp_cost["state_bits"],
                    "used_entries": comp_cost["used_program_entries"],
                },
            }
        )
    # Clocked composition: both components read the same explicit phase clock.
    horizon = 2
    phase = phase_clock_word(horizon)
    left_clk = minimize_clocked(left_chain2, horizon, phase)
    right_clk = minimize_clocked(right, horizon, phase)
    # Right machine data inputs must match left outputs; chain2 outputs (0,1)
    # and right data inputs (0,1), so cascade is defined on shared clock.
    comp_clk = cascade(left_clk["machine"], right_clk["machine"])
    # Direct trace check of clocked cascade vs sequential source simulation.
    clock_checks = 0
    clock_mismatches = 0
    left_source_clock = left_chain2.clock_inputs[0]
    right_source_clock = right.clock_inputs[0]
    for s0 in left_chain2.initial:
        for r0 in right.initial:
            u0 = (left_clk["initial_map"][s0], right_clk["initial_map"][r0])
            source_trace = []
            s, r = s0, r0
            for t in range(horizon):
                a = left_chain2.data_inputs[0]
                b = left_chain2.output[(s, a, left_source_clock)]
                source_trace.append(right.output[(r, b, right_source_clock)])
                s = left_chain2.transition[(s, a, left_source_clock)]
                r = right.transition[(r, b, right_source_clock)]
            actual_trace = []
            u = u0
            for t in range(horizon):
                a = left_chain2.data_inputs[0]
                c = phase[t]
                actual_trace.append(comp_clk.output[(u, a, c)])
                u = comp_clk.transition[(u, a, c)]
            clock_checks += 1
            if tuple(source_trace) != tuple(actual_trace):
                clock_mismatches += 1
    return {
        "constant_clock_cases": cases,
        "clocked_cascade": {
            "horizon": horizon,
            "phase_clock": list(phase),
            "left_states": left_clk["min_state_count"],
            "right_states": right_clk["min_state_count"],
            "cascade_states": len(comp_clk.states),
            "product_bound_holds": len(comp_clk.states)
            <= left_clk["min_state_count"] * right_clk["min_state_count"],
            "trace_checks": clock_checks,
            "trace_mismatches": clock_mismatches,
            "left_recovery_valid": left_clk["verification"]["valid"],
            "right_recovery_valid": right_clk["verification"]["valid"],
        },
    }


def feedback_probe_environment(
    region: InterfaceTransducer,
    *,
    name: str = "probe_env",
) -> InteractionEnvironment:
    """Transparent environment: external symbol i emits region data input i."""
    states = (0,)
    external_inputs = tuple(region.data_inputs)
    external_outputs = tuple(region.outputs)
    emit = {
        (0, i): (i, region.clock_inputs[0])
        for i in region.data_inputs
    }
    transition = {
        (0, i, b): 0
        for i in region.data_inputs
        for b in region.outputs
    }
    observation = {
        (0, i, b): b
        for i in region.data_inputs
        for b in region.outputs
    }
    return InteractionEnvironment(
        name=name,
        states=states,
        external_inputs=external_inputs,
        external_outputs=external_outputs,
        region_data_inputs=region.data_inputs,
        region_clock_inputs=region.clock_inputs,
        region_outputs=region.outputs,
        emit=emit,
        transition=transition,
        observation=observation,
        initial=(0,),
    )


def feedback_report() -> dict[str, Any]:
    # 1. Transparent probe around toggle and branch: coupled trace equals
    #    the region trace for every data word up to the checked horizon.
    toggle = from_mealy(toggle_two_phase(), name="toggle_fb")
    branch = from_mealy(branch_hidden_phase(), name="branch_fb")
    probe_trace_checks = 0
    probe_trace_mismatches = 0
    probe_states: dict[str, int] = {}
    for rname, region, horizon in (
        ("toggle", toggle, 4),
        ("branch", branch, 2),
    ):
        probe = feedback_probe_environment(region)
        coupled = feedback(region, probe)
        probe_states[rname] = len(coupled.states)
        source_clock = region.clock_inputs[0]
        for s0 in region.initial:
            for word in product(region.data_inputs, repeat=horizon):
                s = s0
                expected = []
                for a in word:
                    expected.append(region.output[(s, a, source_clock)])
                    s = region.transition[(s, a, source_clock)]
                u = (s0, 0)
                actual = []
                for a in word:
                    actual.append(coupled.output[(u, a, 0)])
                    u = coupled.transition[(u, a, 0)]
                probe_trace_checks += 1
                if tuple(expected) != tuple(actual):
                    probe_trace_mismatches += 1
    probe = feedback_probe_environment(branch)
    coupled_probe = feedback(branch, probe)
    # 2. Stateful feedback environment: previous region output becomes env
    #    state; emitter ignores external input except as a dummy tick.
    stateful = InteractionEnvironment(
        name="previous_output_env",
        states=(0, 1),
        external_inputs=(0,),
        external_outputs=(0, 1),
        region_data_inputs=(0,),
        region_clock_inputs=(0,),
        region_outputs=(0, 1),
        emit={(0, 0): (0, 0), (1, 0): (0, 0)},
        transition={
            (q, 0, b): b for q in (0, 1) for b in (0, 1)
        },
        observation={
            (q, 0, b): b for q in (0, 1) for b in (0, 1)
        },
        initial=(0,),
    )
    coupled_stateful = feedback(toggle, stateful)
    manual_trace = verify_feedback_trace(toggle, stateful, (0, 0, 0, 0))
    # Direct coupled trace on same external word.
    coupled_walk = []
    u = (0, 0)
    for _ in range(4):
        coupled_walk.append(repr(coupled_stateful.output[(u, 0, 0)]))
        u = coupled_stateful.transition[(u, 0, 0)]
    # 3. Quiescence via feedback: chain2 reaches quiescent state 1; an
    #    environment whose state 1 is quiescent observes a constant output and
    #    emits a constant event, so the joint state (1,1) is quiescent.
    chain2 = from_mealy(chain_family(2), name="chain2_fb")
    quiet_env = InteractionEnvironment(
        name="quiet_env",
        states=(0, 1),
        external_inputs=(0,),
        external_outputs=(0, 1),
        region_data_inputs=(0,),
        region_clock_inputs=(0,),
        region_outputs=(0, 1),
        emit={(0, 0): (0, 0), (1, 0): (0, 0)},
        transition={
            (0, 0, 0): 1,
            (0, 0, 1): 1,
            (1, 0, 0): 1,
            (1, 0, 1): 1,
        },
        observation={
            (0, 0, 0): 0,
            (0, 0, 1): 0,
            (1, 0, 0): 1,
            (1, 0, 1): 1,
        },
        initial=(0,),
        quiescent=(1,),
    )
    coupled_quiet = feedback(chain2, quiet_env)
    quiet_trace = verify_feedback_trace(chain2, quiet_env, (0, 0, 0, 0))
    # 4. Feedback cost of a small closed loop (stateful env around toggle).
    mealy_stateful = MealyMachine(
        name="toggle_self_feedback",
        states=coupled_stateful.states,
        inputs=(0,),
        outputs=coupled_stateful.outputs,
        transition={
            (s, a): coupled_stateful.transition[(s, a, 0)]
            for s in coupled_stateful.states
            for a in (0,)
        },
        output={
            (s, a): coupled_stateful.output[(s, a, 0)]
            for s in coupled_stateful.states
            for a in (0,)
        },
        initial=coupled_stateful.initial,
    )
    fb_layered = layered_baseline_report(mealy_stateful, 3)
    fb_constant = minimize_clocked(
        coupled_stateful, 3, constant_clock_word(3), max_nodes=100_000
    )
    # 5. Feedback with an explicit clock-exporting environment: branch clocked
    #    by the phase word (0,1); external input i selects the data input.
    branch_phase = minimize_clocked(branch, 2, (0, 1))
    clocked_region = branch_phase["machine"]
    clock_env = InteractionEnvironment(
        name="phase_clock_env",
        states=(0, 1),
        external_inputs=tuple(branch.data_inputs),
        external_outputs=tuple(branch.outputs),
        region_data_inputs=tuple(clocked_region.data_inputs),
        region_clock_inputs=tuple(clocked_region.clock_inputs),
        region_outputs=tuple(clocked_region.outputs),
        emit={
            (0, i): (i, 0) for i in branch.data_inputs
        }
        | {
            (1, i): (i, 1) for i in branch.data_inputs
        },
        transition={
            (q, i, b): min(q + 1, 1)
            for q in (0, 1)
            for i in branch.data_inputs
            for b in branch.outputs
        },
        observation={
            (q, i, b): b
            for q in (0, 1)
            for i in branch.data_inputs
            for b in branch.outputs
        },
        initial=(0,),
    )
    coupled_clocked = feedback(clocked_region, clock_env)
    clocked_fb_checks = 0
    clocked_fb_mismatches = 0
    source_clock = branch.clock_inputs[0]
    for s0 in branch.initial:
        for word in product(branch.data_inputs, repeat=2):
            s = s0
            expected = []
            for a in word:
                expected.append(branch.output[(s, a, source_clock)])
                s = branch.transition[(s, a, source_clock)]
            u = (branch_phase["initial_map"][s0], 0)
            actual = []
            for a in word:
                actual.append(coupled_clocked.output[(u, a, 0)])
                u = coupled_clocked.transition[(u, a, 0)]
            clocked_fb_checks += 1
            if tuple(expected) != tuple(actual):
                clocked_fb_mismatches += 1
    # 6. Quiescent environment check list.
    return {
        "probe": {
            "coupled_states_by_region": probe_states,
            "trace_checks": probe_trace_checks,
            "trace_mismatches": probe_trace_mismatches,
            "coupled_quiescent_states": [
                repr(s) for s in quiescent_states(coupled_probe)
            ],
        },
        "stateful_feedback": {
            "coupled_states": len(coupled_stateful.states),
            "manual_traces": manual_trace["traces"],
            "coupled_walk": coupled_walk,
            "trace_matches": list(manual_trace["traces"][0]["trace"])
            == coupled_walk,
        },
        "quiescence": {
            "chain2_quiescent": [repr(s) for s in quiescent_states(chain2)],
            "env_quiescent": [
                repr(q) for q in environment_quiescent_states(quiet_env)
            ],
            "coupled_declared_quiescent": [
                [repr(s), repr(q)] for (s, q) in coupled_quiet.quiescent
            ],
            "coupled_all_quiescent": [
                [repr(x) for x in s] if isinstance(s, tuple) else [repr(s)]
                for s in quiescent_states(coupled_quiet)
            ],
            "quiet_trace": quiet_trace["traces"],
        },
        "feedback_costs": {
            "layered_class_counts": fb_layered["class_counts"],
            "layered_persistent_bits": fb_layered["persistent_bits"],
            "layered_entries": fb_layered["layered_program_entries"],
            "no_clock_state_count": fb_constant["min_state_count"],
            "no_clock_state_bits": fb_constant["state_bits"],
            "no_clock_entries": fb_constant["used_program_entries"],
            "no_clock_valid": fb_constant["verification"]["valid"],
        },
        "clocked_feedback": {
            "phase_clock": [0, 1],
            "region_states": branch_phase["min_state_count"],
            "region_recovery_valid": branch_phase["verification"]["valid"],
            "coupled_states": len(coupled_clocked.states),
            "trace_checks": clocked_fb_checks,
            "trace_mismatches": clocked_fb_mismatches,
        },
    }


def model_separation_scan_two_state(horizon: int = 2) -> dict[str, Any]:
    """Exhaustive 2-state 2-input 2-output sources at horizon T, all canonical clock words."""
    if horizon < 1:
        raise ValueError("horizon must be positive")
    inputs = (0, 1)
    outputs = (0, 1)
    constant = constant_clock_word(horizon)
    phase = phase_clock_word(horizon)
    protocols = restricted_growth_words(horizon)
    counts = {
        "declarations": 0,
        "bounds_ok": 0,
        "constant_matches_round6": 0,
        "phase_matches_round6_free": 0,
        "phase_entries_eq_layered": 0,
        "phase_entries_lt_layered": 0,
        "phase_state_bits_lt_constant": 0,
        "phase_program_bits_lt_constant": 0,
        "any_protocol_state_bits_lt_constant": 0,
        "any_protocol_entries_lt_layered": 0,
        "any_protocol_program_bits_lt_constant": 0,
        "any_protocol_program_bits_lt_layered": 0,
        "any_nonconstant_entries_lt_layered": 0,
        "any_nonconstant_program_bits_lt_layered": 0,
    }
    first: dict[str, Any] = {}
    distribution: dict[str, int] = {}
    for n_trans in product(range(2), repeat=4):
        transition = {
            (s, a): n_trans[s * 2 + ai]
            for s in range(2)
            for ai, a in enumerate(inputs)
        }
        for out_choice in product(range(2), repeat=4):
            output = {
                (s, a): outputs[out_choice[s * 2 + ai]]
                for s in range(2)
                for ai, a in enumerate(inputs)
            }
            for init_mask in range(1, 4):
                initial = tuple(s for s in range(2) if (init_mask >> s) & 1)
                mealy = MealyMachine(
                    name=f"sep2-T{horizon}-{init_mask}",
                    states=(0, 1),
                    inputs=inputs,
                    outputs=outputs,
                    transition=transition,
                    output=output,
                    initial=initial,
                )
                source = from_mealy(mealy)
                layered = layered_baseline_report(mealy, horizon)
                r6 = minimum_stationary_states(mealy, horizon, certificate=False)
                results = {}
                for word in protocols:
                    result = minimize_clocked(
                        source, horizon, word, verify=False, max_nodes=100_000
                    )
                    results[word] = result
                rc = results[constant]
                rp = results[phase]
                counts["declarations"] += 1
                if rc["min_state_count"] == r6["min_stationary_states"]:
                    counts["constant_matches_round6"] += 1
                if rp["min_state_count"] == r6["max_classes"]:
                    counts["phase_matches_round6_free"] += 1
                if rp["used_program_entries"] == layered["layered_program_entries"]:
                    counts["phase_entries_eq_layered"] += 1
                if rp["used_program_entries"] < layered["layered_program_entries"]:
                    counts["phase_entries_lt_layered"] += 1
                if rp["state_bits"] < rc["state_bits"]:
                    counts["phase_state_bits_lt_constant"] += 1
                if rp["program_bits"] < rc["program_bits"]:
                    counts["phase_program_bits_lt_constant"] += 1
                all_bounds = all(
                    r["min_state_count"] >= r6["max_classes"]
                    and r["min_state_count"] <= r6["min_stationary_states"]
                    and r["search_complete"]
                    for r in results.values()
                )
                if all_bounds:
                    counts["bounds_ok"] += 1
                any_state = False
                any_entries = False
                any_prog_const = False
                any_prog_layered = False
                any_nonconstant_entries = False
                any_nonconstant_prog_layered = False
                for word, r in results.items():
                    k_eff = len(set(word))
                    if r["state_bits"] < rc["state_bits"]:
                        any_state = True
                        if "state_bits_lt_constant" not in first:
                            first["state_bits_lt_constant"] = {
                                "declaration": serialize_scan_declaration(
                                    transition, output, initial
                                ),
                                "protocol": list(word),
                                "layered": summarize_layered(layered),
                                "constant": summarize_clocked(rc),
                                "protocol_result": summarize_clocked(r),
                            }
                    if r["used_program_entries"] < layered["layered_program_entries"]:
                        any_entries = True
                        if "entries_lt_layered" not in first:
                            first["entries_lt_layered"] = {
                                "declaration": serialize_scan_declaration(
                                    transition, output, initial
                                ),
                                "protocol": list(word),
                                "layered": summarize_layered(layered),
                                "constant": summarize_clocked(rc),
                                "protocol_result": summarize_clocked(r),
                            }
                        if k_eff >= 2:
                            any_nonconstant_entries = True
                            if "nonconstant_entries_lt_layered" not in first:
                                first["nonconstant_entries_lt_layered"] = {
                                    "declaration": serialize_scan_declaration(
                                        transition, output, initial
                                    ),
                                    "protocol": list(word),
                                    "layered": summarize_layered(layered),
                                    "constant": summarize_clocked(rc),
                                    "protocol_result": summarize_clocked(r),
                                }
                    if r["program_bits"] < rc["program_bits"]:
                        any_prog_const = True
                        if "program_bits_lt_constant" not in first:
                            first["program_bits_lt_constant"] = {
                                "declaration": serialize_scan_declaration(
                                    transition, output, initial
                                ),
                                "protocol": list(word),
                                "layered": summarize_layered(layered),
                                "constant": summarize_clocked(rc),
                                "protocol_result": summarize_clocked(r),
                            }
                    layered_bits = layered["layered_program_bits_uniform"]
                    if r["program_bits"] < layered_bits:
                        any_prog_layered = True
                        if "program_bits_lt_layered" not in first:
                            first["program_bits_lt_layered"] = {
                                "declaration": serialize_scan_declaration(
                                    transition, output, initial
                                ),
                                "protocol": list(word),
                                "layered": summarize_layered(layered),
                                "constant": summarize_clocked(rc),
                                "protocol_result": summarize_clocked(r),
                            }
                        if k_eff >= 2:
                            any_nonconstant_prog_layered = True
                            if "nonconstant_program_bits_lt_layered" not in first:
                                first["nonconstant_program_bits_lt_layered"] = {
                                    "declaration": serialize_scan_declaration(
                                        transition, output, initial
                                    ),
                                    "protocol": list(word),
                                    "layered": summarize_layered(layered),
                                    "constant": summarize_clocked(rc),
                                    "protocol_result": summarize_clocked(r),
                                }
                if any_state:
                    counts["any_protocol_state_bits_lt_constant"] += 1
                if any_entries:
                    counts["any_protocol_entries_lt_layered"] += 1
                if any_prog_const:
                    counts["any_protocol_program_bits_lt_constant"] += 1
                if any_prog_layered:
                    counts["any_protocol_program_bits_lt_layered"] += 1
                if any_nonconstant_entries:
                    counts["any_nonconstant_entries_lt_layered"] += 1
                if any_nonconstant_prog_layered:
                    counts["any_nonconstant_program_bits_lt_layered"] += 1
                best_k = min(r["min_state_count"] for r in results.values())
                best_e = min(r["used_program_entries"] for r in results.values())
                best_p = min(r["program_bits"] for r in results.values())
                key = (
                    f"q={r6['max_classes']},N={r6['min_stationary_states']},"
                    f"minK={best_k},minE={best_e},minP={best_p},"
                    f"b_const={rc['state_bits']},b_phase={rp['state_bits']}"
                )
                distribution[key] = distribution.get(key, 0) + 1
    return {
        "horizon": horizon,
        "protocols": [list(w) for w in protocols],
        "counts": counts,
        "distribution": dict(sorted(distribution.items())),
        "first_by_category": first,
    }


def serialize_scan_declaration(
    transition: dict[tuple[int, int], int],
    output: dict[tuple[int, int], int],
    initial: tuple[int, ...],
) -> dict[str, Any]:
    return {
        "initial": list(initial),
        "transition": {
            f"({s},{a})": transition[(s, a)]
            for s in range(2)
            for a in (0, 1)
        },
        "output": {
            f"({s},{a})": output[(s, a)]
            for s in range(2)
            for a in (0, 1)
        },
    }
