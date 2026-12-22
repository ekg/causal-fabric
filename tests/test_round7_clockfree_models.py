"""Exact tests for Round 7 lane 2: clock-free interface and clock-port models."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.contextual_theory.model import MealyMachine, ceil_log2, layered_residual_realization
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
from experiments.round7_clockfree_models.analysis import (
    analyze_witness,
    composition_report,
    feedback_report,
    model_separation_scan_two_state,
    scan_open_ca_blocks,
    scan_ring_ca_blocks,
)
from experiments.round7_clockfree_models.core import (
    InterfaceTransducer,
    InteractionEnvironment,
    brute_force_min_clocked,
    canonical_clock_word,
    cascade,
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
    to_mealy,
    validate_interface,
    verify_clocked_equivalence,
)
from experiments.round7_clockfree_models.run_all import _brute_force_certificates
from experiments.round7_clockfree_models.witnesses import (
    open_ca_block,
    open_ca_blocks,
    round6_catalog,
    round6_chain_family,
)

LANE_DIR = ROOT / "experiments" / "round7_clockfree_models"


def _results():
    return json.loads((LANE_DIR / "results.json").read_text())


def _summary_pair(machine: InterfaceTransducer, horizon: int):
    mealy = clockfree_to_mealy(machine)
    layered = layered_baseline_report(mealy, horizon)
    constant = minimize_clocked(
        machine, horizon, constant_clock_word(horizon), max_nodes=100_000
    )
    phase = minimize_clocked(
        machine, horizon, phase_clock_word(horizon), max_nodes=100_000
    )
    return mealy, layered, constant, phase


def test_restricted_growth_words_are_canonical_clock_protocols():
    expected_counts = {0: 1, 1: 1, 2: 2, 3: 5, 4: 15, 5: 52}
    for horizon, count in expected_counts.items():
        words = restricted_growth_words(horizon)
        assert len(words) == count == len(set(words))
        for word in words:
            assert len(word) == horizon
            if horizon > 0:
                assert word[0] == 0
                for position in range(1, horizon):
                    assert word[position] <= max(word[:position]) + 1
            assert canonical_clock_word(word) == word
    # Every raw clock word normalizes into the canonical list.
    for raw in ((0, 0, 0), (0, 1, 0), (2, 2, 1), (1, 0, 1, 0)):
        canonical = canonical_clock_word(raw)
        assert canonical in restricted_growth_words(len(raw))


def test_clock_port_report_exact_overhead_components():
    # Horizon 3, 2-symbol clock: 1 bit/symbol, 3 stream bits, generator 3 states.
    report = clock_port_report((0, 0, 1), (0, 1))
    assert report["clock_alphabet_size"] == 2
    assert report["clock_symbol_info_bits"] == 1
    assert report["clock_stream_info_bits"] == 3
    assert report["effective_symbols_used"] == 2
    assert report["phase_generator"] == {
        "states": 3,
        "state_bits": 2,
        "program_entries": 3,
        "program_bits": 3 * (2 + 1),
    }
    # Zero-horizon and singleton-clock ports carry zero information bits.
    assert clock_port_report((), (0,))["clock_stream_info_bits"] == 0
    assert clock_port_report((0, 0, 0), (0,))["clock_symbol_info_bits"] == 0


def test_interface_validation_and_quiescence_semantics():
    chain2 = round6_chain_family(2)
    assert quiescent_states(chain2) == (1,)
    assert chain2.quiescent == (1,)
    branch = from_mealy(branch_hidden_phase())
    assert quiescent_states(branch) == (1, 2)
    toggle = from_mealy(toggle_two_phase())
    assert quiescent_states(toggle) == ()
    rule51 = from_mealy(open_ca_block(51, 1, "pair", (0,)))
    assert quiescent_states(rule51) == ()
    rule255 = from_mealy(open_ca_block(255, 1, "pair", (0,)))
    assert quiescent_states(rule255) == (1,)
    # Blocking semantics: once quiescent, every continuation is absorbed with
    # a constant output.
    for state in quiescent_states(chain2) + quiescent_states(rule255):
        machine = chain2 if state in chain2.states else rule255
        if machine is chain2:
            assert state == 1
        else:
            assert state == 1
        for a in machine.data_inputs:
            for c in machine.clock_inputs:
                assert machine.transition[(state, a, c)] == state
                assert machine.output[(state, a, c)] == machine.output[
                    (state, machine.data_inputs[0], machine.clock_inputs[0])
                ]
    # A declared quiescent state that is not absorbing/constant is rejected.
    bad = InterfaceTransducer(
        name="bad",
        states=(0, 1),
        data_inputs=(0,),
        clock_inputs=(0,),
        outputs=(0, 1),
        transition={(0, 0, 0): 1, (1, 0, 0): 1},
        output={(0, 0, 0): 0, (1, 0, 0): 1},
        initial=(0,),
        quiescent=(0,),
    )
    with pytest.raises(ValueError):
        validate_interface(bad)


def test_t0_and_t1_all_models_coincide():
    portfolio = [
        toggle_two_phase(),
        branch_hidden_phase(),
        chain_family(2),
        open_ca_block(51, 1, "pair", (0,)),
    ]
    for mealy in portfolio:
        source = from_mealy(mealy)
        # T = 0 has no observed outputs; one state, zero entries, zero bits.
        r0 = minimize_clocked(source, 0, ())
        assert r0["min_state_count"] == 1
        assert r0["state_bits"] == 0
        assert r0["used_program_entries"] == 0
        assert r0["program_bits"] == 0
        assert r0["verification"]["valid"]
        direct0 = recover_layered_with_phase_clock(mealy, 0)
        assert direct0["verification"]["valid"]
        assert direct0["used_program_entries"] == 0
        assert direct0["layered_program_entries"] == 0
        # T = 1: phase clock word is the single dummy symbol (0,), so explicit
        # clock and no-clock models coincide exactly, and layered recovery has
        # the same state bit and entry counts.
        _, layered1, const1, phase1 = _summary_pair(source, 1)
        assert const1["clock_word"] == phase1["clock_word"] == [0]
        assert const1["clock_inputs"] == phase1["clock_inputs"] == [0]
        assert const1["state_bits"] == phase1["state_bits"]
        assert const1["min_state_count"] == phase1["min_state_count"]
        assert const1["used_program_entries"] == phase1["used_program_entries"]
        assert const1["program_bits"] == phase1["program_bits"]
        assert const1["clock"]["clock_stream_info_bits"] == 0
        assert phase1["clock"]["clock_stream_info_bits"] == 0
        assert phase1["full_table_entries"] == const1["full_table_entries"]
        assert layered1["max_classes"] == const1["min_state_count"]
        assert layered1["persistent_bits"] == ceil_log2(layered1["max_classes"])
        assert layered1["layered_program_entries"] == const1["used_program_entries"]


def test_direct_phase_clock_recovery_matches_layered_and_solver():
    cases = [
        (toggle_two_phase(), 2),
        (toggle_two_phase(), 3),
        (branch_hidden_phase(), 2),
        (chain_family(4), 4),
        (product_phase_family(2, 2), 2),
        (open_ca_block(255, 2, "pair", (0, 1)), 3),
    ]
    for mealy, horizon in cases:
        direct = recover_layered_with_phase_clock(mealy, horizon)
        layered = layered_baseline_report(mealy, horizon)
        assert direct["verification"]["valid"]
        assert direct["recovery_state_equals_q"]
        assert direct["recovery_entries_equal_layered"]
        assert direct["max_classes"] == layered["max_classes"]
        assert direct["cost"]["state_bits"] == layered["persistent_bits"]
        assert direct["used_program_entries"] == layered["layered_program_entries"]
        assert direct["cost"]["full_table_entries"] == (
            direct["max_classes"] * len(mealy.inputs) * horizon
        )
        assert direct["cost"]["clock"]["clock_stream_info_bits"] == (
            horizon * (ceil_log2(horizon) if horizon > 1 else 0)
        )
        # Solver with exhaustive unique phase symbols obtains the same costs.
        source = from_mealy(mealy)
        phase = minimize_clocked(source, horizon, phase_clock_word(horizon))
        assert phase["verification"]["valid"]
        assert phase["min_state_count"] == layered["max_classes"]
        assert phase["state_bits"] == layered["persistent_bits"]
        assert phase["used_program_entries"] == layered["layered_program_entries"]
        assert phase["state_lower_bound_met"]
        assert phase["entries_lower_bound_met"]
        assert phase["search_complete"]


def test_no_clock_constant_matches_round6_on_witnesses():
    cases = [
        (toggle_two_phase(), 2),
        (toggle_two_phase(), 3),
        (branch_hidden_phase(), 2),
        (branch_hidden_phase(), 3),
        (single_input_three_state_witness(), 2),
        (split_residual_q_achieved(), 3),
        (bit_equal_state_gap_witness(), 2),
        (chain_family(4), 4),
        (product_phase_family(2, 2), 2),
        (open_ca_block(51, 1, "pair", (0,)), 2),
        (open_ca_block(255, 2, "pair", (0, 1)), 3),
    ]
    for mealy, horizon in cases:
        source = from_mealy(mealy)
        r6 = minimum_stationary_states(mealy, horizon, certificate=False)
        layered = layered_baseline_report(mealy, horizon)
        const = minimize_clocked(source, horizon, constant_clock_word(horizon))
        assert const["min_state_count"] == r6["min_stationary_states"]
        assert const["state_bits"] == r6["stationary_bits"]
        assert const["used_program_entries"] == r6["min_stationary_states"] * len(mealy.inputs)
        assert const["program_bits"] == const["used_program_entries"] * (
            const["state_bits"] + (ceil_log2(len(mealy.outputs)) if len(mealy.outputs) > 1 else 0)
        )
        assert const["verification"]["valid"]
        assert layered["class_counts"] == r6["class_counts"]
        assert layered["max_classes"] == r6["max_classes"]
        assert layered["persistent_bits"] == r6["free_bits"]
        assert layered["layered_program_entries"] == sum(
            r6["class_counts"][t] * len(mealy.inputs) for t in range(horizon)
        )


def test_toggle_witness_exact_costs_and_minimality():
    source = from_mealy(toggle_two_phase())
    layered = layered_baseline_report(toggle_two_phase(), 2)
    assert layered["class_counts"] == [1, 1, 1]
    assert layered["max_classes"] == 1
    assert layered["persistent_bits"] == 0
    assert layered["layered_program_entries"] == 2
    const = minimize_clocked(source, 2, (0, 0))
    assert (const["min_state_count"], const["state_bits"]) == (2, 1)
    assert const["used_program_entries"] == 2
    assert const["program_bits"] == 4
    phase = minimize_clocked(source, 2, (0, 1))
    assert (phase["min_state_count"], phase["state_bits"]) == (1, 0)
    assert phase["used_program_entries"] == 2
    assert phase["program_bits"] == 2
    assert phase["clock"]["clock_stream_info_bits"] == 2
    assert phase["full_table_entries"] == 2
    assert phase["state_lower_bound_met"] and phase["entries_lower_bound_met"]
    # T=3 gives a 2-symbol word (0,1,0) with 1 state and 2 entries (< layered 3).
    toggle3 = minimize_clocked(source, 3, (0, 1, 0))
    assert toggle3["min_state_count"] == 1
    assert toggle3["used_program_entries"] == 2
    assert toggle3["state_bits"] == 0
    assert toggle3["clock"]["clock_stream_info_bits"] == 3
    assert toggle3["entries_lower_bound_met"]
    # T=1 is the unique degenerate word; T=2 is the minimal horizon where a
    # 2-symbol clock separates state bits (0 vs 1) from no-clock.
    scan = analyze_witness(source, 2, include_records=False)
    assert scan["layered"]["max_classes"] == 1
    assert scan["no_clock_constant"]["min_state_count"] == 2
    assert scan["explicit_phase_clock"]["min_state_count"] == 1
    assert scan["protocol_scan"]["protocols_checked"] == 2
    assert scan["protocol_scan"]["best_min_state_count"] == 1
    assert scan["protocol_scan"]["best_used_entries"] == 2


def test_chain_family_clock_protocol_frontier_and_recovery():
    # T=3: 2-symbol word (0,0,1) achieves free state bits and fewer entries
    # than both the layered table and the time-invariant machine.
    source = from_mealy(chain_family(3))
    const = minimize_clocked(source, 3, (0, 0, 0))
    assert const["min_state_count"] == 3
    assert const["state_bits"] == 2
    assert const["used_program_entries"] == 3
    assert const["program_bits"] == 9
    two = minimize_clocked(source, 3, (0, 0, 1))
    assert two["min_state_count"] == 1
    assert two["state_bits"] == 0
    assert two["used_program_entries"] == 2
    assert two["program_bits"] == 2
    assert two["clock"]["clock_stream_info_bits"] == 3
    assert two["entries_lower_bound_met"] and two["state_lower_bound_met"]
    phase = minimize_clocked(source, 3, (0, 1, 2))
    assert phase["min_state_count"] == 1
    assert phase["used_program_entries"] == 3
    assert phase["clock"]["clock_stream_info_bits"] == 6
    assert phase["full_table_entries"] == 3
    # T=8 layered q=1 entries=8; no-clock N=8 bits=3 entries=8; a 2-symbol
    # clock (0^7,1) still has 1 state, 2 entries, 8 stream bits.
    chain8 = analyze_witness(
        from_mealy(chain_family(8)),
        8,
        protocol_words=[
            (0, 0, 0, 0, 0, 0, 0, 0),
            (0, 1, 2, 3, 4, 5, 6, 7),
            (0, 0, 0, 0, 0, 0, 0, 1),
        ],
        include_records=False,
    )
    assert chain8["layered"]["max_classes"] == 1
    assert chain8["layered"]["layered_program_entries"] == 8
    assert chain8["no_clock_constant"]["min_state_count"] == 8
    assert chain8["no_clock_constant"]["state_bits"] == 3
    assert chain8["no_clock_constant"]["program_bits"] == 32
    best = chain8["protocol_scan"]["best_program_bits_protocol"]
    assert best["word"] == [0, 0, 0, 0, 0, 0, 0, 1]
    assert best["min_state_count"] == 1
    assert best["used_program_entries"] == 2
    assert best["program_bits"] == 2
    assert best["clock_stream_info_bits"] == 8


def test_branch_single_input_bit_equal_and_split_accounting():
    branch = from_mealy(branch_hidden_phase())
    const = minimize_clocked(branch, 2, (0, 0))
    phase = minimize_clocked(branch, 2, (0, 1))
    assert const["min_state_count"] == 3 and const["state_bits"] == 2
    assert const["used_program_entries"] == 6 and const["program_bits"] == 18
    assert phase["min_state_count"] == 2 and phase["state_bits"] == 1
    assert phase["used_program_entries"] == 6 and phase["program_bits"] == 12
    assert phase["full_table_entries"] == 8
    assert phase["full_table_program_bits"] == 16
    assert phase["clock"]["clock_stream_info_bits"] == 2

    single = from_mealy(single_input_three_state_witness())
    c1 = minimize_clocked(single, 2, (0, 0))
    p1 = minimize_clocked(single, 2, (0, 1))
    assert (c1["min_state_count"], c1["state_bits"], c1["used_program_entries"]) == (
        3,
        2,
        3,
    )
    assert (p1["min_state_count"], p1["state_bits"], p1["used_program_entries"]) == (
        2,
        1,
        4,
    )
    assert c1["program_bits"] == 9 and p1["program_bits"] == 8
    assert p1["entries_lower_bound_met"]

    bit_equal = from_mealy(bit_equal_state_gap_witness())
    c2 = minimize_clocked(bit_equal, 2, (0, 0))
    p2 = minimize_clocked(bit_equal, 2, (0, 1))
    assert (c2["min_state_count"], c2["state_bits"], c2["used_program_entries"]) == (
        4,
        2,
        4,
    )
    assert (p2["min_state_count"], p2["state_bits"], p2["used_program_entries"]) == (
        3,
        2,
        5,
    )
    # Same state bits, strictly larger program bits plus charged clock info:
    # explicit clock differs from time-invariant via program/clock only.
    assert p2["state_bits"] == c2["state_bits"] == 2
    assert p2["program_bits"] == 20 > c2["program_bits"] == 16
    assert p2["clock"]["clock_stream_info_bits"] == 2

    split = from_mealy(split_residual_q_achieved())
    c3 = minimize_clocked(split, 3, (0, 0, 0))
    p3 = minimize_clocked(split, 3, (0, 1, 2))
    assert c3["min_state_count"] == p3["min_state_count"] == 3
    assert c3["used_program_entries"] == 3 < p3["used_program_entries"] == 8
    assert c3["program_bits"] == 9 < p3["program_bits"] == 24
    assert p3["clock"]["clock_stream_info_bits"] == 6


def test_product_phase_two_symbol_clock_beats_both_baselines():
    source = from_mealy(product_phase_family(3, 2))
    const = minimize_clocked(source, 3, (0, 0, 0))
    phase = minimize_clocked(source, 3, (0, 1, 2))
    compressed = minimize_clocked(source, 3, (0, 0, 1))
    assert const["min_state_count"] == 6 and const["state_bits"] == 3
    assert const["used_program_entries"] == 6 and const["program_bits"] == 30
    assert phase["min_state_count"] == 2 and phase["state_bits"] == 1
    assert phase["used_program_entries"] == 6 and phase["program_bits"] == 18
    assert compressed["min_state_count"] == 2 and compressed["state_bits"] == 1
    assert compressed["used_program_entries"] == 4
    assert compressed["program_bits"] == 12
    assert compressed["clock"]["clock_stream_info_bits"] == 3
    assert compressed["entries_lower_bound_met"]
    assert compressed["program_bits"] < phase["program_bits"] < const["program_bits"]


def test_ca_block_witnesses_exact_costs():
    results = _results()["witnesses_ca_blocks"]
    # CA rule 51 on w=1 is NOT-center: periodic 2-cycle analogue of toggle.
    r51 = results["ca_r51_w1_pair_T2"]
    assert r51["layered"]["class_counts"] == [1, 1, 1]
    assert r51["layered"]["max_classes"] == 1
    assert r51["layered"]["layered_program_entries"] == 8
    assert r51["no_clock_constant"]["min_state_count"] == 2
    assert r51["no_clock_constant"]["state_bits"] == 1
    assert r51["no_clock_constant"]["program_bits"] == 16
    assert r51["explicit_phase_clock"]["min_state_count"] == 1
    assert r51["explicit_phase_clock"]["state_bits"] == 0
    assert r51["explicit_phase_clock"]["program_bits"] == 8
    assert r51["explicit_phase_clock"]["clock_stream_info_bits"] == 2
    assert r51["protocol_scan"]["best_used_entries"] == 8

    # CA rule 255 w=2, initial {0,1}, horizon 3: q=2, N=3, layered entries 16.
    # Word (0,1,1) uses 2 states, 12 entries, 36 program bits: strictly below
    # both the layered (48) and time-invariant (48) program bits.
    r255 = results["ca_r255_w2_pair_T3_init01"]
    assert r255["layered"]["class_counts"] == [2, 1, 1, 1]
    assert r255["layered"]["max_classes"] == 2
    assert r255["layered"]["persistent_bits"] == 1
    assert r255["layered"]["layered_program_entries"] == 16
    assert r255["layered"]["layered_program_bits_uniform"] == 48
    assert r255["no_clock_constant"]["min_state_count"] == 3
    assert r255["no_clock_constant"]["state_bits"] == 2
    assert r255["no_clock_constant"]["used_program_entries"] == 12
    assert r255["no_clock_constant"]["program_bits"] == 48
    assert r255["explicit_phase_clock"]["min_state_count"] == 2
    assert r255["explicit_phase_clock"]["state_bits"] == 1
    assert r255["explicit_phase_clock"]["used_program_entries"] == 16
    assert r255["explicit_phase_clock"]["program_bits"] == 48
    best = r255["protocol_scan"]["best_program_bits_protocol"]
    assert best["word"] == [0, 1, 1]
    assert best["min_state_count"] == 2
    assert best["state_bits"] == 1
    assert best["used_program_entries"] == 12
    assert best["program_bits"] == 36
    assert best["clock_stream_info_bits"] == 3
    assert best["entries_lower_bound_met"]

    # CA rule 249 w=2: q=2, N=4; phase clock saves a state bit and 4 program bits.
    r249 = results["ca_r249_w2_pair_T3"]
    assert r249["layered"]["class_counts"] == [1, 2, 2, 1]
    assert r249["no_clock_constant"]["min_state_count"] == 4
    assert r249["explicit_phase_clock"]["min_state_count"] == 2
    assert r249["explicit_phase_clock"]["state_bits"] == 1
    assert r249["explicit_phase_clock"]["program_bits"] == 60
    assert r249["no_clock_constant"]["program_bits"] == 64
    assert r249["explicit_phase_clock"]["clock_stream_info_bits"] == 6

    # CA rule 231 w=2: q=3, N=4; word (0,1,1) has 3 states and 16 entries
    # (below layered 24) and lower-bound-certified entries.
    r231 = results["ca_r231_w2_pair_T3"]
    assert r231["layered"]["class_counts"] == [1, 2, 3, 1]
    assert r231["layered"]["max_classes"] == 3
    assert r231["no_clock_constant"]["min_state_count"] == 4
    assert r231["protocol_scan"]["best_used_entries"] == 16
    best231 = r231["protocol_scan"]["best_entries_protocol"]
    assert best231["word"] == [0, 1, 1]
    assert best231["min_state_count"] == 3
    assert best231["entries_lower_bound_met"]


def test_clocked_solver_cross_checked_by_brute_force():
    toggle = from_mealy(toggle_two_phase())
    r = brute_force_min_clocked(toggle, 2, (0, 0), max_states=2, max_machines=50_000)
    assert r == {
        "min_states": 2,
        "min_entries": 2,
        "machines_tested": 18,
        "bounded": False,
    }
    r = brute_force_min_clocked(toggle, 2, (0, 1), max_states=1, max_machines=50_000)
    assert r["min_states"] == 1 and r["min_entries"] == 2 and not r["bounded"]
    branch = from_mealy(branch_hidden_phase())
    r = brute_force_min_clocked(branch, 2, (0, 1), max_states=2, max_machines=100_000)
    assert r["min_states"] == 2 and r["min_entries"] == 6 and not r["bounded"]
    # No 1-state machine realizes branch under the phase clock.
    small = brute_force_min_clocked(
        branch, 2, (0, 1), max_states=1, max_machines=100_000
    )
    assert small["min_states"] is None and not small["bounded"]
    ca51 = from_mealy(open_ca_block(51, 1, "pair", (0,)))
    r = brute_force_min_clocked(ca51, 2, (0, 0), max_states=2, max_machines=200_000)
    assert r["min_states"] == 2 and r["min_entries"] == 8 and not r["bounded"]
    r = brute_force_min_clocked(ca51, 2, (0, 1), max_states=1, max_machines=200_000)
    assert r["min_states"] == 1 and r["min_entries"] == 8 and not r["bounded"]
    # Brute-force certificate set committed in results matches direct function.
    committed = _results()["brute_force_certificates"]
    direct = _brute_force_certificates()
    assert committed == direct


def test_composition_semantics_and_quiescence():
    report = composition_report()
    cases = {case["name"]: case for case in report["constant_clock_cases"]}
    chain_case = cases["chain2_to_converter"]
    assert chain_case["checks"] == 1 and chain_case["mismatches"] == 0
    assert chain_case["quiescent_preserved"]
    assert chain_case["composition_quiescent_states"] == ["(1, 1)"]
    assert chain_case["cascade_states"] == 4
    assert chain_case["composition_layered"]["class_counts"] == [1, 1, 1, 1]
    assert chain_case["composition_no_clock"] == {
        "state_count": 2,
        "state_bits": 1,
        "used_entries": 2,
    }
    branch_case = cases["branch_to_converter"]
    assert branch_case["checks"] == 4 and branch_case["mismatches"] == 0
    assert branch_case["quiescent_preserved"]
    assert branch_case["composition_quiescent_states"] == ["(1, 1)", "(2, 1)"]
    assert branch_case["cascade_states"] == 6
    assert branch_case["composition_layered"]["class_counts"] == [1, 1, 1]
    clocked = report["clocked_cascade"]
    assert clocked["trace_checks"] == 1 and clocked["trace_mismatches"] == 0
    assert clocked["left_states"] == 1 and clocked["right_states"] == 1
    assert clocked["cascade_states"] == 1
    assert clocked["product_bound_holds"]
    assert clocked["left_recovery_valid"] and clocked["right_recovery_valid"]
    # Mismatched interfaces are rejected.
    left = from_mealy(chain_family(2))
    with pytest.raises(ValueError):
        # construct a right machine whose data inputs differ from left outputs
        bad_right = make_interface_transducer(
            name="bad_right",
            states=(0,),
            data_inputs=(0,),
            clock_inputs=(0,),
            outputs=(0,),
            transition={(0, 0, 0): 0},
            output={(0, 0, 0): 0},
            initial=(0,),
            quiescent=(0,),
        )
        cascade(left, bad_right)


def test_feedback_semantics_clocked_and_quiescence():
    report = feedback_report()
    assert report["probe"]["trace_checks"] == 5
    assert report["probe"]["trace_mismatches"] == 0
    assert report["probe"]["coupled_states_by_region"] == {"toggle": 2, "branch": 3}
    assert report["probe"]["coupled_quiescent_states"] == ["(1, 0)", "(2, 0)"]
    stateful = report["stateful_feedback"]
    assert stateful["trace_matches"]
    assert stateful["manual_traces"][0]["trace"] == ["0", "1", "0", "1"]
    assert stateful["coupled_walk"] == ["0", "1", "0", "1"]
    quiet = report["quiescence"]
    assert quiet["chain2_quiescent"] == ["1"]
    assert quiet["env_quiescent"] == ["1"]
    assert quiet["coupled_declared_quiescent"] == [["1", "1"]]
    assert quiet["coupled_all_quiescent"] == [["1", "1"]]
    assert quiet["quiet_trace"][0]["joint_quiescent_first_index"] == 1
    assert quiet["quiet_trace"][0]["trace"] == ["0", "1", "1", "1"]
    costs = report["feedback_costs"]
    assert costs["layered_class_counts"] == [1, 1, 1, 1]
    assert costs["layered_persistent_bits"] == 0
    assert costs["layered_entries"] == 3
    assert costs["no_clock_state_count"] == 2
    assert costs["no_clock_state_bits"] == 1
    assert costs["no_clock_entries"] == 2
    assert costs["no_clock_valid"]
    clocked = report["clocked_feedback"]
    assert clocked["trace_checks"] == 4 and clocked["trace_mismatches"] == 0
    assert clocked["region_recovery_valid"]
    assert clocked["coupled_states"] == 4


def test_bounded_scans_committed_values():
    results = _results()
    open_scan = results["bounded_scans"]["open_ca_blocks_w1_T234_w2_T23"]
    assert open_scan["declarations"] == 12800
    assert open_scan["gap_count"] == 1203
    assert open_scan["max_bit_gap"] == 1
    assert open_scan["max_state_gap"] == 2
    assert open_scan["distribution_q_N_bits"] == {
        "q=1,N=1,b_free=0,b_stat=0": 4632,
        "q=1,N=2,b_free=0,b_stat=1": 287,
        "q=2,N=2,b_free=1,b_stat=1": 5783,
        "q=2,N=3,b_free=1,b_stat=2": 640,
        "q=2,N=4,b_free=1,b_stat=2": 47,
        "q=3,N=3,b_free=2,b_stat=2": 221,
        "q=3,N=4,b_free=2,b_stat=2": 229,
        "q=4,N=4,b_free=2,b_stat=2": 961,
    }
    assert open_scan["phase_recovery_checks"] == {
        "gap_rows_checked": 1203,
        "phase_state_count_equals_q": 1203,
        "phase_entries_equal_layered": 1203,
        "phase_verification_valid": 1203,
        "phase_state_bits_lt_constant": 974,
        "phase_program_bits_lt_constant": 592,
    }
    # The first q=1,N=2 gap witness is a width-1 CA block; rule 51 pair appears
    # in the recorded first-witness table.
    first = open_scan["first_witness_by_key"]
    assert any("w=1,obs=pair,T=2,b_free=0,b_stat=1,q=1,N=2" in k for k in first)

    ring_scan = results["bounded_scans"]["ring_ca_blocks_N12_T23"]
    assert ring_scan["declarations"] == 5120
    assert ring_scan["gap_count"] == 0
    assert ring_scan["max_bit_gap"] == 0 and ring_scan["max_state_gap"] == 0
    assert ring_scan["distribution_q_N_bits"] == {
        "q=1,N=1,b_free=0,b_stat=0": 1024,
        "q=2,N=2,b_free=1,b_stat=1": 2688,
        "q=3,N=3,b_free=2,b_stat=2": 224,
        "q=4,N=4,b_free=2,b_stat=2": 1184,
    }


def test_model_separation_scans_committed_values():
    results = _results()
    t2 = results["bounded_scans"]["two_state_all_clock_protocols_T2"]
    assert t2["protocols"] == [[0, 0], [0, 1]]
    assert t2["counts"] == {
        "declarations": 768,
        "bounds_ok": 768,
        "constant_matches_round6": 768,
        "phase_matches_round6_free": 768,
        "phase_entries_eq_layered": 768,
        "phase_entries_lt_layered": 0,
        "phase_state_bits_lt_constant": 96,
        "phase_program_bits_lt_constant": 96,
        "any_protocol_state_bits_lt_constant": 96,
        "any_protocol_entries_lt_layered": 672,
        "any_protocol_program_bits_lt_constant": 96,
        "any_protocol_program_bits_lt_layered": 672,
        "any_nonconstant_entries_lt_layered": 0,
        "any_nonconstant_program_bits_lt_layered": 0,
    }
    t3 = results["bounded_scans"]["two_state_all_clock_protocols_T3"]
    assert t3["protocols"] == [
        [0, 0, 0],
        [0, 0, 1],
        [0, 1, 0],
        [0, 1, 1],
        [0, 1, 2],
    ]
    assert t3["counts"] == {
        "declarations": 768,
        "bounds_ok": 768,
        "constant_matches_round6": 768,
        "phase_matches_round6_free": 768,
        "phase_entries_eq_layered": 768,
        "phase_entries_lt_layered": 0,
        "phase_state_bits_lt_constant": 48,
        "phase_program_bits_lt_constant": 48,
        "any_protocol_state_bits_lt_constant": 48,
        "any_protocol_entries_lt_layered": 768,
        "any_protocol_program_bits_lt_constant": 48,
        "any_protocol_program_bits_lt_layered": 768,
        "any_nonconstant_entries_lt_layered": 768,
        "any_nonconstant_program_bits_lt_layered": 768,
    }
    # T=2 scan: every one of the 96 state-bit separations is minimal (horizon 2,
    # two states, two inputs, two outputs).  T=2 has no nonconstant-clock
    # program-entry saving vs layered; T=3 does.
    assert t2["counts"]["any_nonconstant_entries_lt_layered"] == 0
    assert t3["counts"]["any_nonconstant_entries_lt_layered"] > 0


def test_committed_results_manifest_and_all_checks():
    results = _results()
    manifest = json.loads((LANE_DIR / "manifest.json").read_text())
    digest = hashlib.sha256((LANE_DIR / "results.json").read_bytes()).hexdigest()
    assert manifest["results_sha256"] == digest
    for name, expected in manifest["source_sha256"].items():
        actual = hashlib.sha256((LANE_DIR / name).read_bytes()).hexdigest()
        assert actual == expected
    assert all(results["checks"].values()), results["checks"]
    assert results["checks"]["ring_ca_no_gap"]
    assert results["checks"]["open_ca_phase_recovery_complete"]
    assert results["checks"]["two_state_T2_scan_ok"]
    assert results["checks"]["two_state_T3_scan_ok"]
    # Round-6 witness catalog is complete and every protocol search finished
    # within the node budget.
    assert len(results["witnesses_round6"]) == 15
    assert len(results["witnesses_ca_blocks"]) == 7
    for section in ("witnesses_round6", "witnesses_ca_blocks"):
        for entry in results[section].values():
            assert entry["protocol_scan"]["all_searches_complete"]
            assert all(entry["recovery_checks"].values())
            assert entry["round6_cross_check"]["constant_matches_round6"]
            assert entry["round6_cross_check"]["layered_matches_round6"]
    # All named witnesses have solver lower bounds recorded and no invalid
    # verification.
    for entry in results["witnesses_round6"].values():
        for key in ("no_clock_constant", "explicit_phase_clock"):
            assert entry[key]["verification_valid"] is True
            assert entry[key]["search_complete"] is True
    for entry in results["witnesses_ca_blocks"].values():
        for key in ("no_clock_constant", "explicit_phase_clock"):
            assert entry[key]["verification_valid"] is True
            assert entry[key]["search_complete"] is True


def test_analyze_witness_recompute_matches_committed_small_cases():
    committed = _results()
    cases = [
        ("witnesses_round6", "toggle_two_phase_T2", from_mealy(toggle_two_phase()), 2),
        ("witnesses_round6", "branch_hidden_phase_T2", from_mealy(branch_hidden_phase()), 2),
        ("witnesses_ca_blocks", "ca_r51_w1_pair_T2", from_mealy(open_ca_block(51, 1, "pair", (0,))), 2),
    ]
    for section, name, source, horizon in cases:
        fresh = analyze_witness(source, horizon, include_records=False)
        stored = committed[section][name]
        assert fresh["layered"] == stored["layered"]
        assert fresh["no_clock_constant"] == stored["no_clock_constant"]
        assert fresh["explicit_phase_clock"] == stored["explicit_phase_clock"]
        assert fresh["protocol_scan"] == {
            k: v for k, v in stored["protocol_scan"].items() if k != "records"
        }
        assert fresh["round6_cross_check"] == stored["round6_cross_check"]
        assert fresh["recovery_checks"] == stored["recovery_checks"]
