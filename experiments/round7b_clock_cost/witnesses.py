"""Explicit finite witnesses and cost ledgers for Round 7B lane 3 (clock cost)."""

from __future__ import annotations

from typing import Any, Sequence

from experiments.contextual_theory.model import MealyMachine, ceil_log2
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
from experiments.round7b_clock_cost.core import (
    json_safe,
    minimum_clocked_states,
    product_machine,
)


def two_region_product_phase(T: int, q: int) -> MealyMachine:
    """Synchronous product of two copies of ``product_phase_family(T, q)``."""
    one = product_phase_family(T, q)
    return product_machine(one, one, name=f"two_region_product_phase_T{T}_q{q}")


def three_region_product_phase(T: int, q: int) -> MealyMachine:
    """Synchronous product of three copies of ``product_phase_family(T, q)``."""
    one = product_phase_family(T, q)
    two = product_machine(one, one, name=f"tmp_two_T{T}_q{q}")
    return product_machine(two, one, name=f"three_region_product_phase_T{T}_q{q}")


def mixed_toggle_chain_pair() -> MealyMachine:
    """Product of ``toggle_two_phase`` and ``chain_family(3)`` at horizon 3."""
    return product_machine(
        toggle_two_phase(),
        chain_family(3),
        name="mixed_toggle_chain_T3",
    )


def _stationary_cached(
    cache: dict[tuple[str, int], dict[str, Any]],
    machine: MealyMachine,
    horizon: int,
) -> dict[str, Any]:
    key = (machine.name, horizon)
    if key not in cache:
        report = minimum_stationary_states(
            machine, horizon, return_witness=False, certificate=False
        )
        cache[key] = report
    return cache[key]


def cost_entry(
    machine: MealyMachine,
    horizon: int,
    period: int,
    stationary_cache: dict[tuple[str, int], dict[str, Any]] | None = None,
    include_witness: bool = False,
) -> dict[str, Any]:
    """Complete cost ledger for one region/horizon/clock-period triple."""
    cache = stationary_cache if stationary_cache is not None else {}
    stationary = _stationary_cached(cache, machine, horizon)
    clocked = minimum_clocked_states(
        machine,
        horizon,
        period,
        return_witness=include_witness,
        certificate=True,
    )
    q = stationary["max_classes"]
    n_stat = stationary["min_stationary_states"]
    b_stat = stationary["stationary_bits"]
    b_free = stationary["free_bits"]
    n_clk = clocked["clocked_states"]
    b_clk = clocked["clocked_bits"]
    port_bits = clocked["clock_port_bits"]
    n_inputs = len(machine.inputs)
    layered_entries = sum(stationary["class_counts"][t] for t in range(horizon)) * n_inputs
    stationary_entries = n_stat * n_inputs
    program = clocked.get("program", {})
    lower_sim = (n_stat + period - 1) // period
    upper_clock = min(n_stat, q * ((horizon + period - 1) // period)) if horizon > 0 else 1
    entry = {
        "name": machine.name,
        "horizon": horizon,
        "period": period,
        "source_states": len(machine.states),
        "input_alphabet_size": n_inputs,
        "class_counts": stationary["class_counts"],
        "q": q,
        "layered_nonterminal_nodes": stationary["layered_nonterminal_nodes"],
        "free_bits": b_free,
        "stationary_states": n_stat,
        "stationary_bits": b_stat,
        "clocked_states": n_clk,
        "clocked_bits": b_clk,
        "clock_port_bits": port_bits,
        "total_state_plus_port_bits": b_clk + port_bits,
        "clocked_state_gap": n_clk - q,
        "clocked_bit_gap": b_clk - b_free,
        "simulation_lower_bound": lower_sim,
        "clocked_upper_bound": upper_clock,
        "bounds_ok_simulation": lower_sim <= n_clk <= upper_clock,
        "bounds_ok_bits": b_stat - ceil_log2(period) <= b_clk <= b_stat
        and b_clk + port_bits >= b_stat,
        "port_rounding_overhead_bits": b_clk + port_bits - b_stat,
        "layered_program_entries": layered_entries,
        "stationary_program_entries": stationary_entries,
        "dense_clocked_program_entries": program.get("dense_entries"),
        "consulted_clocked_program_entries": program.get("consulted_entries"),
        "congruence_ok": clocked["congruence_ok"],
        "verification": clocked["verification"],
    }
    if include_witness:
        entry["machine_tables"] = json_safe(
            {
                "witness_name": clocked["witness"].name,
                "states": clocked["witness"].states,
                "inputs": clocked["witness"].inputs,
                "outputs": clocked["witness"].outputs,
                "initial": clocked["witness"].initial,
                "transition": [
                    [s, sym, clocked["witness"].transition[(s, sym)]]
                    for s in clocked["witness"].states
                    for sym in clocked["witness"].inputs
                ],
                "output": [
                    [s, sym, clocked["witness"].output[(s, sym)]]
                    for s in clocked["witness"].states
                    for sym in clocked["witness"].inputs
                ],
            }
        )
        entry["partition"] = list(clocked["partition"])
        entry["vertices"] = json_safe(
            [[t, repr(s)] for (t, s) in clocked["vertices"]]
        )
    return entry


def named_witness_report() -> dict[str, Any]:
    """Clock-cost tables for the named Round-6 witnesses."""
    cache: dict[tuple[str, int], dict[str, Any]] = {}
    cases: list[tuple[str, MealyMachine, int, tuple[int, ...]]] = [
        ("toggle_T2", toggle_two_phase(), 2, (1, 2)),
        ("toggle_T3", toggle_two_phase(), 3, (1, 2, 3)),
        ("branch_T2", branch_hidden_phase(), 2, (1, 2)),
        ("branch_T3", branch_hidden_phase(), 3, (1, 2, 3)),
        (
            "single_input_three_state_T2",
            single_input_three_state_witness(),
            2,
            (1, 2),
        ),
        (
            "split_residual_q_achieved_T3",
            split_residual_q_achieved(),
            3,
            (1, 2, 3),
        ),
        (
            "bit_equal_state_gap_T2",
            bit_equal_state_gap_witness(),
            2,
            (1, 2),
        ),
    ]
    rows: list[dict[str, Any]] = []
    for label, machine, horizon, periods in cases:
        for period in periods:
            entry = cost_entry(
                machine,
                horizon,
                period,
                stationary_cache=cache,
                include_witness=(period in (1, min(periods[-1], horizon))),
            )
            entry["label"] = label
            rows.append(entry)
    return {"rows": rows}


def formula_family_report(
    chain_horizons: Sequence[int] = (1, 2, 3, 4, 5, 7, 8, 9),
    chain_large: Sequence[tuple[int, tuple[int, ...]]] = ((16, (1, 4, 8, 16)),),
    product_parameters: Sequence[tuple[int, int]] = (
        (2, 2),
        (2, 3),
        (3, 2),
        (3, 3),
        (4, 2),
        (4, 3),
        (5, 2),
        (5, 3),
        (6, 2),
    ),
) -> dict[str, Any]:
    """Exact verification of the chain and product-phase closed forms."""
    cache: dict[tuple[str, int], dict[str, Any]] = {}
    rows: list[dict[str, Any]] = []

    def add_chain(T: int, periods: Sequence[int]) -> None:
        machine = chain_family(T)
        for period in periods:
            entry = cost_entry(machine, T, period, stationary_cache=cache)
            expected_N = (T + period - 1) // period
            entry.update(
                {
                    "family": "chain_family",
                    "label": f"chain_T{T}",
                    "expected_stationary_states": T,
                    "expected_clocked_states": expected_N,
                    "matches_formula": (
                        entry["stationary_states"] == T
                        and entry["clocked_states"] == expected_N
                    ),
                }
            )
            rows.append(entry)

    for T in chain_horizons:
        add_chain(T, tuple(range(1, T + 1)))
    for T, periods in chain_large:
        add_chain(T, periods)

    for T, q in product_parameters:
        machine = product_phase_family(T, q)
        for period in range(1, T + 1):
            entry = cost_entry(machine, T, period, stationary_cache=cache)
            expected_N = T * q
            expected_clocked = q * ((T + period - 1) // period)
            entry.update(
                {
                    "family": "product_phase_family",
                    "label": f"product_phase_T{T}_q{q}",
                    "expected_stationary_states": expected_N,
                    "expected_clocked_states": expected_clocked,
                    "matches_formula": (
                        entry["stationary_states"] == expected_N
                        and entry["clocked_states"] == expected_clocked
                    ),
                }
            )
            rows.append(entry)
    return {"rows": rows}


def shared_clock_report() -> dict[str, Any]:
    """Multi-region shared-clock accounting on exact product witnesses."""
    cases: list[dict[str, Any]] = [
        {
            "label": "two_product_phase_T2_q2",
            "machines": [product_phase_family(2, 2), product_phase_family(2, 2)],
            "joint": two_region_product_phase(2, 2),
            "horizon": 2,
            "periods": (1, 2),
            "expected_joint_stationary": 2 * 2**2,
            "expected_joint_clocked": {1: 2 * 2**2, 2: 2**2},
        },
        {
            "label": "two_product_phase_T4_q2",
            "machines": [product_phase_family(4, 2), product_phase_family(4, 2)],
            "joint": two_region_product_phase(4, 2),
            "horizon": 4,
            "periods": (1, 2, 4),
            "expected_joint_stationary": 4 * 2**2,
            "expected_joint_clocked": {1: 4 * 2**2, 2: 2 * 2**2, 4: 2**2},
        },
        {
            "label": "three_product_phase_T2_q2",
            "machines": [
                product_phase_family(2, 2),
                product_phase_family(2, 2),
                product_phase_family(2, 2),
            ],
            "joint": three_region_product_phase(2, 2),
            "horizon": 2,
            "periods": (1, 2),
            "expected_joint_stationary": 2 * 2**3,
            "expected_joint_clocked": {1: 2 * 2**3, 2: 2**3},
        },
        {
            "label": "mixed_toggle_chain_T3",
            "machines": [toggle_two_phase(), chain_family(3)],
            "joint": mixed_toggle_chain_pair(),
            "horizon": 3,
            "periods": (1, 2, 3),
            "expected_joint_stationary": 3,
            "expected_joint_clocked": {1: 3, 2: 2, 3: 1},
        },
    ]
    rows: list[dict[str, Any]] = []
    cache: dict[tuple[str, int], dict[str, Any]] = {}
    for case in cases:
        horizon = case["horizon"]
        periods = case["periods"]
        component_rows: list[dict[str, Any]] = []
        for machine in case["machines"]:
            stationary = _stationary_cached(cache, machine, horizon)
            per_period = {}
            for period in periods:
                clocked = minimum_clocked_states(
                    machine, horizon, period, certificate=False
                )
                per_period[str(period)] = {
                    "clocked_states": clocked["clocked_states"],
                    "clocked_bits": clocked["clocked_bits"],
                    "clock_port_bits": clocked["clock_port_bits"],
                }
            component_rows.append(
                {
                    "name": machine.name,
                    "source_states": len(machine.states),
                    "q": stationary["max_classes"],
                    "free_bits": stationary["free_bits"],
                    "stationary_states": stationary["min_stationary_states"],
                    "stationary_bits": stationary["stationary_bits"],
                    "clocked": per_period,
                }
            )
        joint_stationary = minimum_stationary_states(
            case["joint"], horizon, certificate=False
        )
        joint_clocked = {}
        for period in periods:
            clocked = minimum_clocked_states(
                case["joint"], horizon, period, certificate=False
            )
            joint_clocked[str(period)] = {
                "clocked_states": clocked["clocked_states"],
                "clocked_bits": clocked["clocked_bits"],
                "clock_port_bits": clocked["clock_port_bits"],
            }
        m = len(case["machines"])
        sum_free_bits = sum(row["free_bits"] for row in component_rows)
        sum_stationary_bits = sum(row["stationary_bits"] for row in component_rows)
        per_period_summary = {}
        for period in periods:
            p = str(period)
            sum_component_bits = sum(
                row["clocked"][p]["clocked_bits"] for row in component_rows
            )
            port = joint_clocked[p]["clock_port_bits"]
            separate_port = sum(
                row["clocked"][p]["clock_port_bits"] for row in component_rows
            )
            per_period_summary[p] = {
                "sum_component_clocked_state_bits": sum_component_bits,
                "shared_broadcast_state_plus_one_port_bits": (
                    joint_clocked[p]["clocked_bits"] + port
                ),
                "separate_broadcast_state_plus_separate_ports_bits": (
                    sum_component_bits + separate_port
                ),
                "broadcast_port_bits_paid_once": port,
                "separate_ports_total_bits": separate_port,
                "port_bits_saved_by_shared_broadcast": separate_port - port,
            }
        rows.append(
            {
                "label": case["label"],
                "horizon": horizon,
                "num_regions": m,
                "periods": list(periods),
                "components": component_rows,
                "joint": {
                    "name": case["joint"].name,
                    "source_states": len(case["joint"].states),
                    "q": joint_stationary["max_classes"],
                    "free_bits": joint_stationary["free_bits"],
                    "stationary_states": joint_stationary["min_stationary_states"],
                    "stationary_bits": joint_stationary["stationary_bits"],
                    "layered_nonterminal_nodes": joint_stationary["layered_nonterminal_nodes"],
                    "clocked": joint_clocked,
                    "expected_stationary_states": case["expected_joint_stationary"],
                    "expected_clocked_states": {
                        str(p): n for p, n in case["expected_joint_clocked"].items()
                    },
                    "matches_formula": (
                        joint_stationary["min_stationary_states"]
                        == case["expected_joint_stationary"]
                        and all(
                            joint_clocked[str(p)]["clocked_states"]
                            == case["expected_joint_clocked"][p]
                            for p in periods
                        )
                    ),
                },
                "free_bits_sum_components": sum_free_bits,
                "joint_free_bits": joint_stationary["free_bits"],
                "stationary_bits_sum_components": sum_stationary_bits,
                "joint_stationary_bits": joint_stationary["stationary_bits"],
                "stationary_bits_saved_by_joint_shared_phase": (
                    sum_stationary_bits - joint_stationary["stationary_bits"]
                ),
                "per_period": per_period_summary,
            }
        )
    return {"rows": rows}
