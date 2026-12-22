"""Bounded exact scans verifying clock-cost bounds on small Mealy regions."""

from __future__ import annotations

import itertools
from typing import Any, Hashable, Sequence

from experiments.contextual_theory.model import (
    MealyMachine,
    ceil_log2,
    validate_machine,
)
from experiments.round6_invariant.core import minimum_stationary_states
from experiments.round7b_clock_cost.core import (
    json_safe,
    minimum_clocked_states,
)


def _machine_tables(machine: MealyMachine) -> dict[str, Any]:
    return json_safe(
        {
            "name": machine.name,
            "states": machine.states,
            "inputs": machine.inputs,
            "outputs": machine.outputs,
            "initial": machine.initial,
            "transition": [
                [s, a, machine.transition[(s, a)]]
                for s in machine.states
                for a in machine.inputs
            ],
            "output": [
                [s, a, machine.output[(s, a)]]
                for s in machine.states
                for a in machine.inputs
            ],
        }
    )


def _check_region_periods(
    machine: MealyMachine,
    horizon: int,
    periods: Sequence[int],
    distributions: dict[str, dict[str, int]],
    stats: dict[str, Any],
) -> list[str]:
    violations: list[str] = []
    stationary = minimum_stationary_states(machine, horizon, certificate=False)
    q = stationary["max_classes"]
    n_stat = stationary["min_stationary_states"]
    b_stat = stationary["stationary_bits"]
    b_free = stationary["free_bits"]
    clock_reports: dict[int, dict[str, Any]] = {}
    for period in periods:
        report = minimum_clocked_states(machine, horizon, period, certificate=False)
        clock_reports[period] = report
        n_clk = report["clocked_states"]
        b_clk = report["clocked_bits"]
        port = report["clock_port_bits"]
        key = f"{q},{n_stat},{n_clk}"
        distributions[str(period)][key] = distributions[str(period)].get(key, 0) + 1
        lower_sim = (n_stat + period - 1) // period
        upper = min(n_stat, q * ((horizon + period - 1) // period))
        if not (lower_sim <= n_clk <= upper):
            violations.append(
                f"{machine.name} T={horizon} P={period}: "
                f"clocked={n_clk} outside [{lower_sim},{upper}]"
            )
        if period == 1 and n_clk != n_stat:
            violations.append(
                f"{machine.name} T={horizon}: P=1 clocked={n_clk} != stationary={n_stat}"
            )
        if period >= horizon and horizon > 0 and n_clk != q:
            violations.append(
                f"{machine.name} T={horizon} P={period}: full phase clocked={n_clk} != q={q}"
            )
        if not (b_stat - ceil_log2(period) <= b_clk <= b_stat):
            violations.append(
                f"{machine.name} T={horizon} P={period}: bit bound failed"
            )
        if not (b_clk + port >= b_stat):
            violations.append(
                f"{machine.name} T={horizon} P={period}: state+port conservation failed"
            )
        if n_clk < q:
            violations.append(f"{machine.name}: clocked {n_clk} below q {q}")
        # Period-divisibility monotonicity: a P' clock refines a P clock when P | P'.
        for smaller in periods:
            if smaller < period and period % smaller == 0:
                if n_clk > clock_reports[smaller]["clocked_states"]:
                    violations.append(
                        f"{machine.name} T={horizon}: P={period} not refining P={smaller}"
                    )
        if (
            "example_periodic_collapse" not in stats
            and period < horizon
            and n_clk == q
            and n_stat > q
        ):
            stats["example_periodic_collapse"] = {
                "horizon": horizon,
                "period": period,
                "q": q,
                "stationary_states": n_stat,
                "clocked_states": n_clk,
                "machine": _machine_tables(machine),
            }
        if (
            "example_no_clock_improvement" not in stats
            and period == 2
            and horizon >= 3
            and n_clk == n_stat
            and n_stat > q
        ):
            stats["example_no_clock_improvement"] = {
                "horizon": horizon,
                "period": period,
                "q": q,
                "stationary_states": n_stat,
                "clocked_states": n_clk,
                "machine": _machine_tables(machine),
            }
    if any(r["clocked_bits"] < b_stat for r in clock_reports.values()):
        stats["rows_with_state_bit_saving"] = (
            stats.get("rows_with_state_bit_saving", 0) + 1
        )
    if any(
        clock_reports[period]["total_state_plus_port_bits"] > b_stat
        for period in periods
        if period <= horizon
    ):
        stats["rows_with_port_rounding_overhead"] = (
            stats.get("rows_with_port_rounding_overhead", 0) + 1
        )
    return violations


def scan_two_state_two_input(
    horizon: int,
    periods: Sequence[int] = (1, 2, 3),
) -> dict[str, Any]:
    """Exhaustive scan of all 2-state, 2-input, 2-output Mealy machines, all S0."""
    states = (0, 1)
    inputs = (0, 1)
    outputs = (0, 1)
    slots = [(s, a) for s in states for a in inputs]
    distributions: dict[str, dict[str, int]] = {str(p): {} for p in periods}
    violations: list[str] = []
    stats: dict[str, Any] = {}
    row_count = 0
    for trans_choice in itertools.product(range(len(states)), repeat=len(slots)):
        transition = {slot: trans_choice[i] for i, slot in enumerate(slots)}
        for out_choice in itertools.product(
            range(len(outputs)), repeat=len(slots)
        ):
            output = {slot: out_choice[i] for i, slot in enumerate(slots)}
            for r in (1, 2):
                for initial in itertools.combinations(states, r):
                    machine = MealyMachine(
                        name=f"scan2_h{horizon}_n{row_count}",
                        states=states,
                        inputs=inputs,
                        outputs=outputs,
                        transition=transition,
                        output=output,
                        initial=initial,
                    )
                    validate_machine(machine)
                    row_count += 1
                    violations.extend(
                        _check_region_periods(
                            machine,
                            horizon,
                            periods,
                            distributions,
                            stats,
                        )
                    )
                    if len(violations) >= 10:
                        break
                if len(violations) >= 10:
                    break
            if len(violations) >= 10:
                break
        if len(violations) >= 10:
            break
    return {
        "family": "all_2_state_2_input_2_output_all_S0",
        "horizon": horizon,
        "periods": list(periods),
        "row_count": row_count,
        "expected_row_count": 256 * 3,
        "violations": violations[:10],
        "violation_count": len(violations),
        "distributions_q_NT_NP": distributions,
        "stats": stats,
    }


def scan_three_state_one_input(
    horizon: int,
    periods: Sequence[int] = (1, 2, 3),
) -> dict[str, Any]:
    """Exhaustive scan of all 3-state, 1-input, 2-output Mealy machines, all S0."""
    states = (0, 1, 2)
    inputs = (0,)
    outputs = (0, 1)
    slots = [(s, a) for s in states for a in inputs]
    distributions: dict[str, dict[str, int]] = {str(p): {} for p in periods}
    violations: list[str] = []
    stats: dict[str, Any] = {}
    row_count = 0
    for trans_choice in itertools.product(range(len(states)), repeat=len(slots)):
        transition = {slot: trans_choice[i] for i, slot in enumerate(slots)}
        for out_choice in itertools.product(
            range(len(outputs)), repeat=len(slots)
        ):
            output = {slot: out_choice[i] for i, slot in enumerate(slots)}
            for r in (1, 2, 3):
                for initial in itertools.combinations(states, r):
                    machine = MealyMachine(
                        name=f"scan3_h{horizon}_n{row_count}",
                        states=states,
                        inputs=inputs,
                        outputs=outputs,
                        transition=transition,
                        output=output,
                        initial=initial,
                    )
                    validate_machine(machine)
                    row_count += 1
                    violations.extend(
                        _check_region_periods(
                            machine,
                            horizon,
                            periods,
                            distributions,
                            stats,
                        )
                    )
                    if len(violations) >= 10:
                        break
                if len(violations) >= 10:
                    break
            if len(violations) >= 10:
                break
        if len(violations) >= 10:
            break
    return {
        "family": "all_3_state_1_input_2_output_all_S0",
        "horizon": horizon,
        "periods": list(periods),
        "row_count": row_count,
        "expected_row_count": 216 * 7,
        "violations": violations[:10],
        "violation_count": len(violations),
        "distributions_q_NT_NP": distributions,
        "stats": stats,
    }


def run_scans() -> dict[str, Any]:
    """Bounded deterministic scan suite used by the driver and tests."""
    scans: dict[str, Any] = {}
    for horizon, periods in (
        (2, (1, 2, 3)),
        (3, (1, 2, 3, 4)),
        (4, (1, 2, 3, 4, 5)),
    ):
        scans[f"two_state_2in_2out_T{horizon}"] = scan_two_state_two_input(
            horizon, periods
        )
    for horizon, periods in (
        (2, (1, 2, 3)),
        (3, (1, 2, 3, 4)),
        (4, (1, 2, 3, 4, 5)),
    ):
        scans[f"three_state_1in_2out_T{horizon}"] = scan_three_state_one_input(
            horizon, periods
        )
    return {
        "scans": scans,
        "total_rows": sum(s["row_count"] for s in scans.values()),
        "total_violations": sum(s["violation_count"] for s in scans.values()),
    }
