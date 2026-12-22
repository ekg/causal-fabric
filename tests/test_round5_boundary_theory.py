"""Exact tests for Round 5 lane 3 boundary-process theory."""

from __future__ import annotations

import ast
import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from experiments.contextual_theory.model import (
    Environment,
    LayeredTransducer,
    MealyMachine,
    minimize_mealy,
)
from experiments.round5_boundary_theory import checker
from experiments.round5_boundary_theory import core
from experiments.round5_boundary_theory import fixtures


@pytest.fixture(scope="module")
def results():
    return checker.run_checks()


def test_TraceAutomaton_projection_inclusion_and_schedules():
    const = core.constant_stream_automaton((0, 1))
    full = core.full_automaton((0, 1))
    alt = core.alternating_automaton((0, 1))
    periodic = core.periodic_stream_automaton((0, 1))
    assert core.trace_words(const, 2) == {
        (), (0,), (1,), (0, 0), (1, 1)
    }
    assert core.per_time_alphabets(const, 3) == ((0, 1), (0, 1), (0, 1))
    assert core.per_time_alphabets(full, 3) == ((0, 1), (0, 1), (0, 1))
    assert core.per_time_alphabets(alt, 3) == ((0, 1), (0, 1), (0, 1))
    assert core.per_time_alphabets(periodic, 3) == ((0,), (1,), (0,))
    # Every allowed word respects its per-time alphabets.
    for gen in (const, full, alt, periodic):
        for horizon in (1, 2, 3):
            assert core.trace_words(gen, horizon) <= core.projection_words(gen, horizon)
    assert not core.projection_equal(const, 2)
    assert core.projection_equal(full, 2)
    assert core.projection_equal(periodic, 2)
    assert not core.projection_equal(alt, 2)
    assert core.projection_words(const, 2) == {
        (), (0,), (1,), (0, 0), (0, 1), (1, 0), (1, 1)
    }
    # The constructed alphabet-abstraction automaton has exactly P_T(L).
    const_alph = core.alphabet_abstraction_automaton(const, 2)
    assert core.trace_words(const_alph, 2) == core.projection_words(const, 2)


def test_exact_main_fixture_costs_and_witnesses():
    R = fixtures.memory_coupling_region()
    procs = fixtures.process_library()
    const = core.exact_stationary_minimal_realization(R, procs["constant_streams"])
    full = core.exact_stationary_minimal_realization(R, procs["all_streams"])
    assert const["min_states"] == 1 and const["persistent_bits"] == 0
    assert full["min_states"] == 2 and full["persistent_bits"] == 1
    assert const["machines_tested"] == 1
    assert full["machines_tested"] == 87

    const_lay = core.exact_layered_minimal_realization(
        R, procs["constant_streams"], 2
    )
    full_lay = core.exact_layered_minimal_realization(R, procs["all_streams"], 2)
    assert const_lay["min_max_states"] == 1
    assert const_lay["persistent_bits"] == 0
    assert const_lay["reachable_layer_counts"] == [1, 1, 1]
    assert full_lay["min_max_states"] == 2
    assert full_lay["persistent_bits"] == 1
    assert full_lay["reachable_layer_counts"] == [1, 2, 1]
    assert full_lay["lower_bound_witness"] is not None
    lb = full_lay["lower_bound_witness"]
    assert lb["layer"] == 1 and lb["symbol"] == "0"
    assert lb["first_required"] == ["0", 0]
    assert lb["second_required"] == ["1", 0]

    # Alternating: free-clock layered can use one state per layer; stationary
    # still needs phase memory.  Single periodic stream is projection-exact.
    alt_lay = core.exact_layered_minimal_realization(
        R, procs["alternating_two_phases"], 3
    )
    alt_stat = core.exact_stationary_minimal_realization(
        R, procs["alternating_two_phases"]
    )
    assert alt_lay["persistent_bits"] == 0
    assert alt_stat["persistent_bits"] == 1
    per_lay = core.exact_layered_minimal_realization(
        R, procs["periodic_alternating_phase0"], 3
    )
    per_stat = core.exact_stationary_minimal_realization(
        R, procs["periodic_alternating_phase0"]
    )
    assert per_lay["persistent_bits"] == 0
    assert per_stat["persistent_bits"] == 1

    # Quotient costs change with temporal correlation as well.
    const_q = core.exact_stationary_quotient(R, procs["constant_streams"])
    full_q = core.exact_stationary_quotient(R, procs["all_streams"])
    assert const_q["min_states"] == 1 and const_q["persistent_bits"] == 0
    assert full_q["min_states"] == 2 and full_q["persistent_bits"] == 1
    const_lq = core.exact_layered_quotient(R, procs["constant_streams"], 2)
    full_lq = core.exact_layered_quotient(R, procs["all_streams"], 2)
    assert const_lq["persistent_bits"] == 0
    assert full_lq["persistent_bits"] == 1
    assert minimize_mealy(R).state_count == 2
    assert minimize_mealy(R).bits == 1


def test_trace_restricted_witness_validity_directly():
    R = fixtures.memory_coupling_region()
    const = core.constant_stream_automaton((0, 1))
    full = core.full_automaton((0, 1))

    one_state = MealyMachine(
        "one_const0", (0,), (0, 1), (0, 1),
        {(0, 0): 0, (0, 1): 0},
        {(0, 0): 0, (0, 1): 0},
        (0,),
    )
    assert core.trace_restricted_valid_stationary(R, const, one_state, {0: 0})[0]
    assert not core.trace_restricted_valid_stationary(R, full, one_state, {0: 0})[0]
    # Identity region is a 2-state valid stationary replacement on full.
    assert core.trace_restricted_valid_stationary(R, full, R, {0: 0})[0]

    const_lay = core.exact_layered_minimal_realization(R, const, 2)
    full_lay = core.exact_layered_minimal_realization(R, full, 2)
    # Rebuild and validate the checker's layered witnesses.
    for gen, res in ((const, const_lay), (full, full_lay)):
        layers = tuple(tuple(layer) for layer in res["witness_layers"])
        trans = {
            ast.literal_eval(k): ast.literal_eval(v)
            for k, v in res["witness_transition"].items()
        }
        out = {
            ast.literal_eval(k): ast.literal_eval(v)
            for k, v in res["witness_output"].items()
        }
        init_map = {
            ast.literal_eval(k): ast.literal_eval(v)
            for k, v in res["initial_map"].items()
        }
        machine = LayeredTransducer(
            "witness", (0, 1), (0, 1), layers, trans, out,
            tuple(sorted(set(init_map.values()), key=repr)),
        )
        ok, cex = core.trace_restricted_valid_layered(
            R, gen, machine, init_map, 2
        )
        assert ok, cex


def test_monotonicity_scan_exact_summary():
    scan = checker.monotonicity_scan_report()
    assert scan["language_count"] == 25
    assert scan["subset_pair_count"] == 196
    assert scan["monotonicity_violations"] == []
    assert scan["alphabet_upper_violations_arb"] == []
    assert scan["alphabet_upper_violations_quot"] == []
    assert scan["arb_le_quot_violations"] == []
    assert scan["structural_projection_equal_count"] == 13
    assert scan["alphabet_cost_exact_count"] == 17
    assert len(scan["strict_alphabet_abstraction_indices"]) == 8
    assert scan["strict_alphabet_abstraction_indices"] == [9, 11, 14, 16, 17, 19, 21, 23]
    assert scan["cost_exact_without_structural_indices"] == [10, 12, 20, 22]
    assert scan["strict_quotient_gap_indices"] == []
    for rec in scan["records"]:
        assert rec["arb_min_max_states"] <= rec["quot_min_max_states"]
        assert rec["arb_bits"] <= rec["quot_bits"]
        assert rec["arb_min_max_states"] <= rec["projection_min_max_states"]
        assert rec["arb_bits"] <= rec["projection_bits"]


def test_direct_monotonicity_and_alphabet_upper_on_fixture():
    R = fixtures.memory_coupling_region()
    const = core.constant_stream_automaton((0, 1))
    full = core.full_automaton((0, 1))
    const_gen = core.trie_automaton("Lconst", core.trace_words(const, 2), (0, 1))
    full_gen = core.trie_automaton("Lfull", core.trace_words(full, 2), (0, 1))
    assert core.trace_words(const_gen, 2) <= core.trace_words(full_gen, 2)
    c_const = core.exact_layered_minimal_realization(R, const_gen, 2)
    c_full = core.exact_layered_minimal_realization(R, full_gen, 2)
    assert c_const["min_max_states"] <= c_full["min_max_states"]
    assert c_const["persistent_bits"] <= c_full["persistent_bits"]
    # P_T(const) is full at T=2.
    proj = core.projection_words(const, 2)
    assert proj == core.trace_words(full, 2)
    assert core.trace_words(const, 2) < proj


def test_product_exactness_theorem_fixtures():
    report = checker.product_shuffle_report()
    assert report["product_theorem_violations"] == []
    rows = {(r["case"], r["horizon"]): r for r in report["product_cases"]}
    for case in ("full_full", "periodic_pair", "periodic_full"):
        for horizon in (2, 3):
            assert rows[(case, horizon)]["product_projection_equal"] is True
    for case in ("const_const", "const_full"):
        for horizon in (2, 3):
            assert rows[(case, horizon)]["product_projection_equal"] is False
    # Direct product construction check: product of full and full is exact.
    full = core.full_automaton((0, 1))
    prod = core.product_automaton(full, full)
    assert core.projection_equal(prod, 2)
    # Product of two constant streams has the same per-time alphabet as full
    # product but sorted words miss switching tuples.
    const = core.constant_stream_automaton((0, 1))
    prod_const = core.product_automaton(const, const)
    assert core.per_time_alphabets(prod_const, 2) == core.per_time_alphabets(
        core.product_automaton(full, full), 2
    )
    assert not core.projection_equal(prod_const, 2)


def test_shuffle_exactness_fixtures():
    report = checker.product_shuffle_report()
    rows = {(r["case"], r["horizon"]): r for r in report["shuffle_cases"]}
    for horizon in (2, 3):
        assert rows[("full01_shuffle_fullx", horizon)]["shuffle_projection_equal"] is True
        assert rows[("const01_shuffle_fullx", horizon)]["shuffle_projection_equal"] is False
        assert rows[("const01_shuffle_fullx", horizon)]["shuffle_subset_of_projection"] is True
    assert rows[("const01_shuffle_fullx", 2)]["first_projection_not_shuffle"] == [0, 1]
    assert rows[("full01_shuffle_fullx", 2)]["shuffle_word_count"] == 13
    # Direct recheck of the T=2 strict witness.
    const = core.constant_stream_automaton((0, 1))
    fullx = core.full_automaton((2,))
    shuffled = core.shuffle_language(
        core.trace_words(const, 2), (0, 1),
        core.trace_words(fullx, 2), (2,), 2,
    )
    proj = core.finite_language_projection(shuffled, (0, 1, 2), 2)
    assert shuffled < proj
    assert (0, 1) in proj and (0, 1) not in shuffled


def test_feedback_fixture_exact_coupled_cost_and_alphabet_strictness(results):
    fb = results["feedback"]
    assert fb["coupled_words_equal_constant_prefixes_T3"] is True
    assert fb["coupled_constant_stream_invariant_on_all_reachable_pairs"] is True
    assert fb["coupled_schedules_T3"] == [[0, 1], [0, 1], [0, 1]]
    assert fb["coupled_infinite_alphabet"] == [0, 1]
    assert fb["coupled_stationary_one_state_valid"] is True
    assert fb["coupled_stationary_exact"] == {"min_states": 1, "persistent_bits": 0}
    for horizon in ("2", "3"):
        assert fb["coupled_layered_exact"][horizon]["valid_one_state_per_layer"] is True
        assert fb["coupled_layered_exact"][horizon]["persistent_bits"] == 0
    assert fb["emitted_language_layered_T2_bits"] == 0
    assert fb["emitted_language_layered_T3_bits"] == 0
    assert fb["emitted_language_stationary_bits"] == 0
    assert fb["alphabet_abstraction_layered_T2_bits"] == 1
    assert fb["alphabet_abstraction_layered_T3_bits"] == 1
    assert fb["alphabet_abstraction_stationary_bits"] == 1
    assert fb["alphabet_abstraction_strict"] is True
    assert fb["feedback_ignored_comparison"]["languages_differ"] is True
    assert fb["feedback_ignored_comparison"]["coupled_words_T3"] == [
        [], [1], [1, 0], [1, 0, 1]
    ]
    assert fb["feedback_ignored_comparison"]["held_q_fixed_words_T3"] == [
        [], [1], [1, 1], [1, 1, 1]
    ]

    # Direct check of coupling equality with trace semantics on L(R,E).
    region = fixtures.feedback_observer_region()
    env = fixtures.feedback_self_read_environment((0, 1))
    one = MealyMachine(
        "one", (0,), (0, 1), (0, 1),
        {(0, 0): 0, (0, 1): 0},
        {(0, 0): 0, (0, 1): 1},
        (0,),
    )
    assert core.coupled_stationary_validity(region, env, one, {0: 0})[0]
    const = core.constant_stream_automaton((0, 1))
    assert core.trace_restricted_valid_stationary(region, const, one, {0: 0})[0]
    bad = MealyMachine(
        "bad", (0,), (0, 1), (0, 1),
        {(0, 0): 0, (0, 1): 0},
        {(0, 0): 0, (0, 1): 0},
        (0,),
    )
    assert not core.coupled_stationary_validity(region, env, bad, {0: 0})[0]
    assert not core.trace_restricted_valid_stationary(region, const, bad, {0: 0})[0]


def test_distributional_separation_exact_fractions(results):
    dist = results["distribution"]
    assert dist["iid_fair_rows"]["iid_fair_T2"]["distributions_equal"] is True
    assert dist["iid_fair_rows"]["iid_fair_T3"]["distributions_equal"] is True
    assert dist["iid_fair_rows"]["iid_fair_T2"]["total_variation"] == "0"
    assert dist["iid_fair_rows"]["iid_fair_T3"]["total_variation"] == "0"
    assert dist["iid_fair_rows"]["iid_fair_T2"]["all_probabilities_equal_2_to_minus_T"] is True
    assert dist["iid_fair_rows"]["iid_fair_T3"]["all_probabilities_equal_2_to_minus_T"] is True
    assert dist["deterministic_zero_T3"]["state0_output_word"] == [1, 1, 1]
    assert dist["deterministic_zero_T3"]["state1_output_word"] == [0, 0, 0]
    assert dist["deterministic_zero_T3"]["distributions_equal"] is False
    assert dist["deterministic_zero_T3"]["total_variation"] == "1"
    asym = dist["constant_stream_law_asymmetric_T3"]
    assert asym["distributions_equal"] is False
    assert asym["total_variation"] == "1/3"
    assert asym["state0_distribution"] == {"(0, 0, 0)": "2/3", "(1, 1, 1)": "1/3"}
    assert asym["state1_distribution"] == {"(0, 0, 0)": "1/3", "(1, 1, 1)": "2/3"}

    # Direct exact rational arithmetic.
    region = fixtures.swapped_output_region()
    iid = core.iid_word_distribution(
        (0, 1), 2, {0: Fraction(1, 2), 1: Fraction(1, 2)}
    )
    d0 = core.output_word_distribution(region, 0, iid)
    d1 = core.output_word_distribution(region, 1, iid)
    assert core.distributions_equal(d0, d1)
    assert core.distribution_total_variation(d0, d1) == Fraction(0)
    zero = {(0, 0): Fraction(1)}
    z0 = core.output_word_distribution(region, 0, zero)
    z1 = core.output_word_distribution(region, 1, zero)
    assert z0 == {(1, 1): Fraction(1)}
    assert z1 == {(0, 0): Fraction(1)}
    assert core.distribution_total_variation(z0, z1) == Fraction(1)


def test_quotient_and_replacement_inequality_and_cost_conventions(results):
    scan = results["monotonicity_scan_T2"]
    assert all(r["arb_le_quot_ok"] for r in scan["records"])
    assert results["main_fixture"]["full_interface_quotient_states"] == 2
    assert results["main_fixture"]["full_interface_quotient_bits"] == 1
    cost = results["cost_conventions"]
    assert "environment_states" in cost
    assert "persistent_bits" in cost
    assert "runtime" in cost


def test_results_json_round_trip_and_determinism(results):
    path = ROOT / "experiments" / "round5_boundary_theory" / "results.json"
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert json.loads(json.dumps(results, sort_keys=True)) == loaded
    # Re-running the deterministic checker must produce the same object.
    again = checker.run_checks()
    assert json.loads(json.dumps(again, sort_keys=True)) == loaded
    assert "_meta" in loaded and "canonical_json_sha256_without_meta" in loaded["_meta"]
