"""Exact tests for Round 7B lane 3: clock/phase information cost."""

from __future__ import annotations

import hashlib
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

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
    brute_force_min_clocked_states,
    check_clocked_partition,
    clock_situation_diagram,
    clocked_inputs,
    minimum_clocked_states,
    periodic_schedule,
    product_machine,
    verify_clocked_replacement,
)
from experiments.round7b_clock_cost.scans import (
    scan_three_state_one_input,
    scan_two_state_two_input,
)
from experiments.round7b_clock_cost.witnesses import (
    cost_entry,
    formula_family_report,
    named_witness_report,
    shared_clock_report,
    two_region_product_phase,
)

LANE_DIR = ROOT / "experiments" / "round7b_clock_cost"


def _manual_clocked_trace_valid(source, candidate, initial_map, horizon, schedule):
    for s0 in source.initial:
        for word in itertools.product(source.inputs, repeat=horizon):
            s = s0
            u = initial_map[s0]
            for t, a in enumerate(word):
                sym = (schedule[t], a)
                if source.output[(s, a)] != candidate.output[(u, sym)]:
                    return False
                s = source.transition[(s, a)]
                u = candidate.transition[(u, sym)]
    return True


def test_periodic_schedule_and_clocked_input_alphabet():
    assert periodic_schedule(1, 4) == (0, 0, 0, 0)
    assert periodic_schedule(2, 4) == (0, 1, 0, 1)
    assert periodic_schedule(3, 5) == (0, 1, 2, 0, 1)
    assert periodic_schedule(5, 3) == (0, 1, 2)
    assert periodic_schedule(3, 0) == ()
    assert clocked_inputs((0, 1), (0, 1)) == ((0, 0), (0, 1), (1, 0), (1, 1))
    assert clocked_inputs((0,), (7,)) == ((0, 7),)
    diagram = clock_situation_diagram(branch_hidden_phase(), 2, periodic_schedule(2, 2))
    assert diagram["clock_symbols"] == (0, 1)
    assert diagram["clock_labels"] == [0, 1, 1]
    assert len(diagram["vertices"]) == 3


def test_clocked_solver_matches_stationary_at_p1_and_full_phase_at_P_ge_T():
    cases = [
        (toggle_two_phase(), 2),
        (toggle_two_phase(), 3),
        (branch_hidden_phase(), 2),
        (branch_hidden_phase(), 3),
        (single_input_three_state_witness(), 2),
        (split_residual_q_achieved(), 3),
        (bit_equal_state_gap_witness(), 2),
        (chain_family(4), 4),
        (product_phase_family(3, 2), 3),
    ]
    for machine, horizon in cases:
        stationary = minimum_stationary_states(machine, horizon, certificate=False)
        q = stationary["max_classes"]
        n_stat = stationary["min_stationary_states"]
        p1 = minimum_clocked_states(machine, horizon, 1, return_witness=True)
        assert p1["clocked_states"] == n_stat
        assert p1["congruence_ok"]
        assert p1["verification"]["valid"]
        assert p1["verification"]["reachable_state_count"] == n_stat
        for period in range(2, horizon + 1):
            report = minimum_clocked_states(
                machine, horizon, period, return_witness=True
            )
            assert report["clocked_states"] >= q
            assert report["clocked_states"] <= n_stat
            assert report["congruence_ok"]
            assert report["verification"]["valid"]
            assert report["verification"]["reachable_state_count"] == report[
                "clocked_states"
            ]
            if period >= horizon:
                assert report["clocked_states"] == q
                assert report["clocked_bits"] == stationary["free_bits"]
        # A period larger than the horizon still has distinct phase symbols.
        larger = minimum_clocked_states(machine, horizon, horizon + 1)
        assert larger["clocked_states"] == q
        assert larger["clock_port_bits"] == ceil_log2(horizon + 1)


def test_named_clocked_bounds_conservation_and_independent_trace_check():
    cases = [
        (toggle_two_phase(), 3, (1, 2, 3)),
        (branch_hidden_phase(), 2, (1, 2)),
        (branch_hidden_phase(), 3, (1, 2, 3)),
        (single_input_three_state_witness(), 2, (1, 2)),
        (split_residual_q_achieved(), 3, (1, 2, 3)),
        (bit_equal_state_gap_witness(), 2, (1, 2)),
    ]
    for machine, horizon, periods in cases:
        stationary = minimum_stationary_states(
            machine, horizon, return_witness=False, certificate=False
        )
        q = stationary["max_classes"]
        n_stat = stationary["min_stationary_states"]
        b_stat = stationary["stationary_bits"]
        b_free = stationary["free_bits"]
        layered_entries = (
            sum(stationary["class_counts"][t] for t in range(horizon))
            * len(machine.inputs)
        )
        stationary_entries = n_stat * len(machine.inputs)
        for period in periods:
            report = minimum_clocked_states(
                machine, horizon, period, return_witness=True
            )
            n_clk = report["clocked_states"]
            b_clk = report["clocked_bits"]
            port = report["clock_port_bits"]
            assert report["congruence_ok"]
            assert report["bounds_ok_q_layered"]
            assert q <= n_clk <= n_stat
            assert ceil_log2(period) == port
            assert (n_stat + period - 1) // period <= n_clk
            assert n_clk <= min(
                n_stat, q * ((horizon + period - 1) // period)
            )
            assert b_stat - ceil_log2(period) <= b_clk <= b_stat
            assert b_clk + port >= b_stat
            assert report["total_state_plus_port_bits"] == b_clk + port
            assert report["layered_nonterminal_nodes"] == sum(
                stationary["class_counts"][:horizon]
            )
            assert report["program"]["dense_entries"] == n_clk * period * len(
                machine.inputs
            )
            assert report["program"]["consulted_entries"] <= report["program"]["dense_entries"]
            assert report["program"]["dense_entries"] >= stationary_entries
            assert stationary_entries <= layered_entries
            witness = report["witness"]
            initial_map = report["initial_map"]
            schedule = periodic_schedule(period, horizon)
            if len(machine.inputs) ** horizon <= 16:
                assert _manual_clocked_trace_valid(
                    machine, witness, initial_map, horizon, schedule
                )
            # Independent certificate check on the returned partition.
            diagram = clock_situation_diagram(machine, horizon, schedule)
            assert check_clocked_partition(
                report["partition"],
                diagram["clock_labels"],
                diagram["outputs"],
                diagram["successors"],
                len(machine.inputs),
            )
            assert report["verification"]["reachable_state_count"] == n_clk


def test_minimal_clocked_brute_force_witnesses():
    toggle = toggle_two_phase()
    bf = brute_force_min_clocked_states(toggle, 3, 2, max_states=1)
    assert bf["min_states"] == 1
    assert not bf["truncated"]
    assert minimum_clocked_states(toggle, 3, 2)["clocked_states"] == 1

    chain4 = chain_family(4)
    assert brute_force_min_clocked_states(chain4, 4, 2, max_states=1)["min_states"] is None
    bf2 = brute_force_min_clocked_states(chain4, 4, 2, max_states=2)
    assert bf2["min_states"] == 2
    assert not bf2["truncated"]
    assert minimum_clocked_states(chain4, 4, 2)["clocked_states"] == 2

    chain5 = chain_family(5)
    bf_none = brute_force_min_clocked_states(chain5, 5, 2, max_states=2)
    assert bf_none["min_states"] is None
    assert not bf_none["truncated"]
    assert minimum_clocked_states(chain5, 5, 2)["clocked_states"] == 3

    branch = branch_hidden_phase()
    bf_branch = brute_force_min_clocked_states(branch, 2, 2, max_states=1)
    assert bf_branch["min_states"] is None
    assert not bf_branch["truncated"]
    assert minimum_clocked_states(branch, 2, 2)["clocked_states"] == 2


def test_chain_family_exact_formula_binary_and_nonbinary_protocol_overhead():
    cache = {}
    for T in range(1, 10):
        machine = chain_family(T)
        for period in range(1, T + 1):
            entry = cost_entry(machine, T, period, stationary_cache=cache)
            n_exp = (T + period - 1) // period
            assert entry["stationary_states"] == T
            assert entry["q"] == 1
            assert entry["free_bits"] == 0
            assert entry["stationary_bits"] == ceil_log2(T)
            assert entry["clocked_states"] == n_exp
            assert entry["clocked_bits"] == ceil_log2(n_exp)
            assert entry["clock_port_bits"] == ceil_log2(period)
            assert entry["total_state_plus_port_bits"] >= entry["stationary_bits"]
            assert entry["port_rounding_overhead_bits"] in (0, 1)
            assert entry["bounds_ok_simulation"]
            assert entry["congruence_ok"]
            assert entry["verification"]["valid"]

    # T = 16 selected periods (power-of-two and non-power-of-two).
    T = 16
    for period in (1, 4, 8, 16):
        entry = cost_entry(chain_family(T), T, period, stationary_cache=cache)
        assert entry["clocked_states"] == (T + period - 1) // period
        assert entry["stationary_bits"] == 4
        assert entry["total_state_plus_port_bits"] == 4
        assert entry["port_rounding_overhead_bits"] == 0

    # Binary clock P=2 halves the chain state count and saves exactly one state bit.
    for T in range(2, 10):
        entry = cost_entry(chain_family(T), T, 2, stationary_cache=cache)
        assert entry["clocked_states"] == (T + 1) // 2
        assert entry["stationary_bits"] - entry["clocked_bits"] == 1
        assert entry["clock_port_bits"] == 1
        assert entry["total_state_plus_port_bits"] == entry["stationary_bits"]

    # Nonbinary periods can leave a one-bit rounding overhead and fail to save
    # the full ceil(log2 P) state bits.
    e7 = cost_entry(chain_family(7), 7, 3, stationary_cache=cache)
    assert (e7["clocked_states"], e7["stationary_bits"], e7["clocked_bits"]) == (3, 3, 2)
    assert e7["clock_port_bits"] == 2
    assert e7["total_state_plus_port_bits"] == 4
    assert e7["port_rounding_overhead_bits"] == 1
    assert e7["stationary_bits"] - e7["clocked_bits"] == 1 < ceil_log2(3)
    e4 = cost_entry(chain_family(4), 4, 3, stationary_cache=cache)
    assert e4["clocked_states"] == 2
    assert e4["port_rounding_overhead_bits"] == 1
    e7p5 = cost_entry(chain_family(7), 7, 5, stationary_cache=cache)
    assert e7p5["clocked_states"] == 2
    assert e7p5["port_rounding_overhead_bits"] == 1


def test_product_phase_family_exact_formula_and_nonbinary_rounding():
    cache = {}
    cases = [
        (2, 2, range(1, 3)),
        (2, 3, range(1, 3)),
        (3, 2, range(1, 4)),
        (3, 3, range(1, 4)),
        (4, 2, range(1, 5)),
        (4, 3, range(1, 5)),
        (5, 2, range(1, 6)),
        (6, 2, range(1, 7)),
        (5, 3, (1, 3, 4, 5)),
    ]
    for T, q, periods in cases:
        machine = product_phase_family(T, q)
        for period in periods:
            entry = cost_entry(machine, T, period, stationary_cache=cache)
            expected = q * ((T + period - 1) // period)
            assert entry["stationary_states"] == T * q
            assert entry["q"] == q
            assert entry["free_bits"] == ceil_log2(q)
            assert entry["stationary_bits"] == ceil_log2(T * q)
            assert entry["clocked_states"] == expected
            assert entry["clocked_bits"] == ceil_log2(expected)
            assert entry["clock_port_bits"] == ceil_log2(period)
            assert entry["total_state_plus_port_bits"] >= entry["stationary_bits"]
            assert entry["bounds_ok_simulation"]
            assert entry["bounds_ok_bits"]
            assert entry["congruence_ok"]
            assert entry["verification"]["valid"]
    # (T,q)=(4,2) is power-of-two friendly: state+port exactly equals b_stat.
    e = cost_entry(product_phase_family(4, 2), 4, 2, stationary_cache=cache)
    assert (e["clocked_states"], e["clocked_bits"], e["clock_port_bits"]) == (4, 2, 1)
    assert e["total_state_plus_port_bits"] == e["stationary_bits"] == 3
    # q=3 is not a power of two, so full-phase and partial clocks can exhibit
    # one-bit rounding overhead in the state+port sum.
    e5 = cost_entry(product_phase_family(5, 3), 5, 5, stationary_cache=cache)
    assert (e5["clocked_states"], e5["clocked_bits"], e5["clock_port_bits"]) == (3, 2, 3)
    assert e5["stationary_bits"] == 4
    assert e5["total_state_plus_port_bits"] == 5
    assert e5["port_rounding_overhead_bits"] == 1
    # P=2 value for (5,3) is checked from committed results to keep test time bounded.
    results = json.loads((LANE_DIR / "results.json").read_text())
    row = next(
        row
        for row in results["formula_families"]["rows"]
        if row["family"] == "product_phase_family"
        and row["horizon"] == 5
        and row["q"] == 3
        and row["period"] == 2
    )
    assert row["clocked_states"] == 9
    assert row["clocked_bits"] == 4
    assert row["clock_port_bits"] == 1
    assert row["total_state_plus_port_bits"] == 5
    assert row["port_rounding_overhead_bits"] == 1
    assert row["matches_formula"]


def test_periodic_behavior_and_short_clock_recovers_free_cost():
    toggle = toggle_two_phase()
    r = minimum_clocked_states(toggle, 3, 2, return_witness=True)
    assert r["max_classes"] == 1
    assert r["free_bits"] == 0
    assert r["clocked_states"] == 1
    assert r["clocked_bits"] == 0
    assert r["clock_port_bits"] == 1
    assert r["total_state_plus_port_bits"] == 1
    witness = r["witness"]
    assert witness.states == (0,)
    assert witness.output[(0, (0, 0))] == 0
    assert witness.output[(0, (1, 0))] == 1
    assert witness.transition[(0, (0, 0))] == 0
    assert witness.transition[(0, (1, 0))] == 0
    assert _manual_clocked_trace_valid(
        toggle, witness, r["initial_map"], 3, periodic_schedule(2, 3)
    )
    assert minimum_clocked_states(toggle, 3, 1)["clocked_states"] == 2
    assert minimum_clocked_states(toggle, 3, 3)["clocked_states"] == 1

    branch = branch_hidden_phase()
    assert minimum_clocked_states(branch, 3, 1)["clocked_states"] == 3
    assert minimum_clocked_states(branch, 3, 2)["clocked_states"] == 3
    assert minimum_clocked_states(branch, 3, 3)["clocked_states"] == 2
    assert minimum_clocked_states(branch, 2, 2)["clocked_states"] == 2

    bit_equal = bit_equal_state_gap_witness()
    assert minimum_clocked_states(bit_equal, 2, 1)["clocked_states"] == 4
    assert minimum_clocked_states(bit_equal, 2, 2)["clocked_states"] == 3


def test_explicit_clock_port_total_state_plus_port_and_program_accounting():
    cache = {}
    rows = []
    for machine, horizon, periods in [
        (toggle_two_phase(), 2, (2,)),
        (branch_hidden_phase(), 2, (2,)),
        (bit_equal_state_gap_witness(), 2, (2,)),
        (split_residual_q_achieved(), 3, (2, 3)),
        (chain_family(8), 8, (2, 8)),
        (product_phase_family(5, 3), 5, (5,)),
    ]:
        for period in periods:
            rows.append(
                cost_entry(machine, horizon, period, stationary_cache=cache)
            )
    for row in rows:
        assert row["total_state_plus_port_bits"] >= row["stationary_bits"]
        assert row["port_rounding_overhead_bits"] >= 0
        n_inputs = row["input_alphabet_size"]
        assert row["dense_clocked_program_entries"] == (
            row["clocked_states"] * row["period"] * n_inputs
        )
        assert row["consulted_clocked_program_entries"] <= row[
            "dense_clocked_program_entries"
        ]
        assert row["dense_clocked_program_entries"] >= row[
            "stationary_program_entries"
        ]
        assert row["stationary_program_entries"] <= row["layered_program_entries"]
    by_label = {(row["name"], row["period"]): row for row in rows}
    # Full phase port recovers free-clock state cost, but port bits are charged.
    b2 = by_label[("branch_hidden_phase", 2)]
    assert b2["clocked_states"] == b2["q"] == 2
    assert b2["clocked_bits"] == b2["free_bits"] == 1
    assert b2["clock_port_bits"] == 1
    assert b2["total_state_plus_port_bits"] == b2["stationary_bits"] == 2
    bit_equal = by_label[("bit_equal_state_gap_witness", 2)]
    assert bit_equal["clocked_states"] == bit_equal["q"] == 3
    assert bit_equal["clocked_bits"] == 2
    assert bit_equal["clock_port_bits"] == 1
    assert bit_equal["stationary_bits"] == 2
    assert bit_equal["total_state_plus_port_bits"] == 3
    split_full = by_label[("split_residual_q_achieved", 3)]
    assert split_full["clocked_states"] == 3
    assert split_full["clocked_bits"] == 2
    assert split_full["clock_port_bits"] == 2
    assert split_full["total_state_plus_port_bits"] == 4
    chain8 = by_label[("chain_T8", 8)]
    assert (chain8["clocked_states"], chain8["clocked_bits"], chain8["clock_port_bits"]) == (1, 0, 3)
    assert chain8["stationary_bits"] == 3
    assert chain8["total_state_plus_port_bits"] == 3
    assert chain8["dense_clocked_program_entries"] == 8
    assert chain8["layered_program_entries"] == 8
    assert chain8["stationary_program_entries"] == 8
    prod5 = by_label[("product_phase_T5_q3", 5)]
    assert prod5["clocked_states"] == 3
    assert prod5["clocked_bits"] == 2
    assert prod5["clock_port_bits"] == 3
    assert prod5["stationary_bits"] == 4
    assert prod5["total_state_plus_port_bits"] == 5


def test_shared_clock_multi_region_accounting():
    report = shared_clock_report()
    assert len(report["rows"]) == 4
    rows = {row["label"]: row for row in report["rows"]}

    two4 = rows["two_product_phase_T4_q2"]
    assert two4["num_regions"] == 2
    assert two4["free_bits_sum_components"] == two4["joint_free_bits"] == 2
    assert two4["stationary_bits_sum_components"] == 6
    assert two4["joint_stationary_bits"] == 4
    assert two4["stationary_bits_saved_by_joint_shared_phase"] == 2
    assert two4["joint"]["stationary_states"] == 16
    for period in ("1", "2", "4"):
        summary = two4["per_period"][period]
        port = two4["joint"]["clocked"][period]["clock_port_bits"]
        assert summary["broadcast_port_bits_paid_once"] == port
        assert summary["separate_ports_total_bits"] == 2 * port
        assert summary["port_bits_saved_by_shared_broadcast"] == port
        assert summary["shared_broadcast_state_plus_one_port_bits"] == (
            two4["joint"]["clocked"][period]["clocked_bits"] + port
        )
    assert two4["joint"]["clocked"]["4"]["clocked_states"] == 4

    three2 = rows["three_product_phase_T2_q2"]
    assert three2["num_regions"] == 3
    assert three2["stationary_bits_sum_components"] == 6
    assert three2["joint_stationary_bits"] == 4
    assert three2["stationary_bits_saved_by_joint_shared_phase"] == 2
    assert three2["free_bits_sum_components"] == three2["joint_free_bits"] == 3
    assert three2["joint"]["stationary_states"] == 16
    assert three2["joint"]["clocked"]["2"]["clocked_states"] == 8
    assert three2["per_period"]["2"]["port_bits_saved_by_shared_broadcast"] == 2

    mixed = rows["mixed_toggle_chain_T3"]
    assert mixed["free_bits_sum_components"] == mixed["joint_free_bits"] == 0
    assert mixed["stationary_bits_sum_components"] == 3
    assert mixed["joint_stationary_bits"] == 2
    assert mixed["stationary_bits_saved_by_joint_shared_phase"] == 1
    assert mixed["joint"]["stationary_states"] == 3
    assert mixed["joint"]["clocked"]["3"]["clocked_states"] == 1
    assert mixed["per_period"]["3"]["port_bits_saved_by_shared_broadcast"] == 2


def test_bounded_scans_fresh_and_committed():
    fresh = scan_two_state_two_input(3, (1, 2, 3, 4))
    assert fresh["row_count"] == fresh["expected_row_count"] == 768
    assert fresh["violation_count"] == 0
    for period in ("1", "2", "3", "4"):
        assert sum(fresh["distributions_q_NT_NP"][period].values()) == 768
    assert "example_periodic_collapse" in fresh["stats"]
    assert "example_no_clock_improvement" in fresh["stats"]

    fresh3 = scan_three_state_one_input(2, (1, 2, 3))
    assert fresh3["row_count"] == fresh3["expected_row_count"] == 1512
    assert fresh3["violation_count"] == 0

    results = json.loads((LANE_DIR / "results.json").read_text())
    scans = results["scans"]
    assert scans["total_rows"] == 6840
    assert scans["total_violations"] == 0
    for name, scan in scans["scans"].items():
        assert scan["violation_count"] == 0, name
        assert scan["row_count"] == scan["expected_row_count"]
        for period, distribution in scan["distributions_q_NT_NP"].items():
            assert sum(distribution.values()) == scan["row_count"]
        assert scan["stats"].get("rows_with_state_bit_saving", 0) > 0


def test_committed_results_manifest_and_checks():
    results_path = LANE_DIR / "results.json"
    manifest_path = LANE_DIR / "manifest.json"
    results_bytes = results_path.read_bytes()
    results = json.loads(results_bytes)
    manifest = json.loads(manifest_path.read_text())
    assert hashlib.sha256(results_bytes).hexdigest() == manifest["results_sha256"]
    for source_name, digest in manifest["source_sha256"].items():
        actual = hashlib.sha256((LANE_DIR / source_name).read_bytes()).hexdigest()
        assert actual == digest, source_name
    checks = results["checks"]
    assert checks["named"]["all_bounds_ok"]
    assert checks["named"]["all_verifications_reachable"]
    assert checks["families"]["all_formula_matches"]
    assert checks["families"]["all_bounds_ok"]
    assert checks["shared_clock"]["all_formula_matches"]
    assert checks["shared_clock"]["all_shared_ports_charged_once"]
    assert checks["shared_clock"]["all_joint_coding_not_worse_than_sum_bits"]
    assert checks["scans"]["all_scans_clean"]
    assert checks["chain_protocol_rounding_overhead"]["min"] == 0
    assert checks["chain_protocol_rounding_overhead"]["max"] == 1
    assert checks["chain_binary_clock_state_saving"]["all_save_one_bit"]
    assert results["lane"] == "round7b_clock_cost"
    assert len(results["named_witnesses"]["rows"]) == 17
    assert len(results["formula_families"]["rows"]) == 77
    assert len(results["shared_clock"]["rows"]) == 4

    named = {
        (row["label"], row["period"]): row
        for row in results["named_witnesses"]["rows"]
    }
    assert named[("toggle_T3", 2)]["clocked_states"] == 1
    assert named[("toggle_T3", 2)]["clocked_bits"] == 0
    assert named[("toggle_T3", 3)]["total_state_plus_port_bits"] == 2
    assert named[("branch_T3", 2)]["clocked_states"] == 3
    assert named[("branch_T3", 3)]["clocked_states"] == 2
    assert named[("bit_equal_state_gap_T2", 2)]["clocked_states"] == 3


def test_shared_clock_product_machine_structure():
    one = product_phase_family(2, 2)
    joint = two_region_product_phase(2, 2)
    assert len(joint.states) == len(one.states) ** 2
    assert len(joint.inputs) == 1
    # The product of two input-1 machines has input ((0,0),); verify a few steps.
    stationary = minimum_stationary_states(joint, 2, certificate=False)
    assert stationary["min_stationary_states"] == 8
    assert stationary["max_classes"] == 4
    mixed = product_machine(toggle_two_phase(), chain_family(3))
    assert len(mixed.inputs) == 1
    assert len(mixed.outputs) == 2 * 2
    assert minimum_stationary_states(mixed, 3, certificate=False)[
        "min_stationary_states"
    ] == 3
