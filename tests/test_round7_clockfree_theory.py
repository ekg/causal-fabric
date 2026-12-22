"""Tests for Round 7 lane 1: clock-free interaction/interface theory."""

from __future__ import annotations

import hashlib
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
from experiments.round7_clockfree_theory import checks
from experiments.round7_clockfree_theory.core import (
    InterfaceProcess,
    blocked_set,
    brute_force_min_interface_states,
    brute_force_min_phase_region_states,
    clock_source,
    closed_component_cost,
    compose,
    compose_with_identity,
    enabled_events,
    enabled_set,
    enabled_state_formula,
    end_states,
    interface_to_mealy,
    is_quiescent_trace,
    mealy_to_interface,
    observe_language,
    observe_trace,
    open_loop_env,
    phase_clock_bus_for,
    phase_clock_region,
    phase_clock_system,
    process_cost,
    project_trace,
    quiescent_states,
    reachable_layers,
    search_phase_sources,
    serialize_process,
    trace_composition_table,
    trace_language,
    trace_pairs,
    unclocked_open_loop_system,
    unclocked_system_from_candidate,
    validate_process,
    verify_interface_open_loop,
    verify_phase_clock_region,
)

LANE_DIR = ROOT / "experiments" / "round7_clockfree_theory"


# ---------------------------------------------------------------------------
# Core definitions, traces, blocking, quiescence
# ---------------------------------------------------------------------------

def test_process_basics_and_validation():
    proc = InterfaceProcess(
        name="basic",
        states=(0, 1),
        initial=(0,),
        alphabet=("x", "y"),
        transition={(0, "x"): 1, (1, "y"): 0},
        ports=(("out", "out"), ("in", "in")),
    )
    validate_process(proc)
    assert enabled_events(proc, 0) == ("x",)
    assert blocked_set(proc, 0) == frozenset({"y"})
    assert enabled_set(proc, 1) == frozenset({"y"})
    assert quiescent_states(proc) == ()
    assert trace_language(proc, 3) == {(), ("x",), ("x", "y"), ("x", "y", "x")}
    assert end_states(proc, ("x", "y")) == frozenset({0})
    assert end_states(proc, ("y",)) == frozenset()
    assert is_quiescent_trace(proc, ("x", "y", "x", "y")) is False

    quiet = InterfaceProcess("quiet", (0,), (0,), ("x",), {})
    validate_process(quiet)
    assert quiescent_states(quiet) == (0,)
    assert is_quiescent_trace(quiet, ()) is True
    assert trace_language(quiet, 3) == {()}
    # Validation rejects malformed transitions and duplicate alphabets.
    for bad in (
        InterfaceProcess("bad1", (0,), (0,), ("x",), {(0, "y"): 0}),
        InterfaceProcess("bad2", (0,), (0,), ("x", "x"), {}),
        InterfaceProcess("bad3", (0,), (1,), ("x",), {}),
    ):
        try:
            validate_process(bad)
            raise AssertionError("expected validation failure")
        except ValueError:
            pass


def test_reachable_layers_and_cost_vector_exact():
    proc = InterfaceProcess(
        "toggle",
        (0, 1),
        (0,),
        ("c",),
        {(0, "c"): 1, (1, "c"): 0},
    )
    layers = reachable_layers(proc, 3)
    assert [sorted(layer) for layer in layers] == [[0], [1], [0], [1]]
    cost = process_cost(proc, 2)
    assert cost["states_le_h"] == 2
    assert cost["states_lt_h"] == 2
    assert cost["state_bits"] == 1
    assert cost["table_entries"] == 2
    assert cost["declared_alphabet_size"] == 1
    assert cost["port_count"] == 0
    # Horizon 0: no transitions needed.
    cost0 = process_cost(proc, 0)
    assert cost0["states_le_h"] == 1
    assert cost0["table_entries"] == 0
    assert cost0["state_bits"] == 0


# ---------------------------------------------------------------------------
# Compositionality, blocking, quiescence, feedback, substitutivity
# ---------------------------------------------------------------------------

def test_trace_compositionality_and_enabled_formula_bounded():
    res = checks.compositionality_checks(max_len=3)
    assert res["all_ok"]
    assert res["composition_checks"] == 195
    assert res["trace_mismatch_count"] == 0
    assert res["enabled_formula_checks"] == 462
    assert res["enabled_formula_mismatch_count"] == 0
    assert res["blocking_monotone_failure_count"] == 0


def test_composition_simple_explicit_examples():
    P = InterfaceProcess(
        "P", (0, 1), (0,), ("x", "p"), {(0, "x"): 1, (1, "x"): 0, (1, "p"): 1}
    )
    Q = InterfaceProcess(
        "Q", (0,), (0,), ("x", "q"), {(0, "x"): 0, (0, "q"): 0}
    )
    events = ("x", "p", "q")
    projs = [{"x": "x", "p": "p"}, {"x": "x", "q": "q"}]
    check = trace_composition_table([P, Q], events, projs, max_len=3)
    assert check["equal"]
    product = check["product"]
    # Identity one-component composition.
    one = compose_with_identity(P)
    assert trace_language(one, 4) == trace_language(P, 4)
    assert len(one.states) == len(P.states)
    # Enabled formula matches directly computed product transitions.
    for vec in product.states:
        assert set(enabled_events(product, vec)) == set(
            enabled_state_formula([P, Q], vec, events, projs)
        )


def test_associativity_commutativity_observation():
    res = checks.associativity_checks(max_len=4)
    assert res["all_ok"]
    assert res["associativity_ok"]
    assert res["commutativity_ok"]
    assert res["observation_commutes_ok"]
    assert res["flat_states"] == res["nested_states"] == 4
    assert res["flat_trace_count"] == 55


def test_blocking_quiescence_deadlock_and_feedback():
    res = checks.blocking_quiescence_feedback_checks()
    assert res["all_ok"]
    deadlock = res["deadlock"]
    assert deadlock["each_factor_nonquiescent"]
    assert deadlock["product_quiescent"]
    assert deadlock["product_traces"] == [[]]
    assert res["handshake_feedback_traces"] == [
        [],
        ["req"],
        ["req", "ack"],
        ["req", "ack", "req"],
        ["req", "ack", "req", "ack"],
    ]
    assert res["handshake_expected_ok"]
    assert res["feedback_blocking_deadlock_quiescent"] is True


def test_substitutivity_trace_congruence():
    res = checks.substitutivity_check()
    assert res["all_ok"]
    assert res["component_trace_equal"]
    assert res["product_trace_equal"]
    assert res["observed_equal"]
    assert res["state_counts"] == [2, 1, 4, 2]


# ---------------------------------------------------------------------------
# Mealy embedding, collapse theorem
# ---------------------------------------------------------------------------

def test_mealy_interface_round_trip_and_verification():
    machine = branch_hidden_phase()
    proc = mealy_to_interface(machine)
    validate_process(proc)
    assert set(proc.alphabet) == {
        (a, b) for a in machine.inputs for b in machine.outputs
    }
    back = interface_to_mealy(proc)
    assert back.states == machine.states
    assert back.inputs == machine.inputs
    assert back.outputs == machine.outputs
    assert back.initial == machine.initial
    for s in machine.states:
        for a in machine.inputs:
            assert back.output[(s, a)] == machine.output[(s, a)]
            assert back.transition[(s, a)] == machine.transition[(s, a)]
    map0 = {machine.initial[0]: 0}
    ver = verify_interface_open_loop(proc, machine, map0, horizon=2)
    assert ver["valid"]
    # A blocked/wrong one-state process is not valid for the branch source.
    bad = InterfaceProcess(
        "bad",
        (0,),
        (0,),
        proc.alphabet,
        {(0, (0, 0)): 0, (0, (1, 0)): 0},
    )
    ver_bad = verify_interface_open_loop(bad, machine, map0, horizon=2)
    assert ver_bad["valid"] is False


def test_collapse_minima_on_round6_witnesses():
    for machine, horizon in (
        (toggle_two_phase(), 2),
        (branch_hidden_phase(), 2),
        (single_input_three_state_witness(), 2),
        (split_residual_q_achieved(), 3),
        (bit_equal_state_gap_witness(), 2),
        (chain_family(5), 5),
        (product_phase_family(2, 2), 2),
    ):
        r6 = minimum_stationary_states(machine, horizon, return_witness=True)
        system = unclocked_system_from_candidate(
            machine, r6["witness"], r6["initial_map"], horizon
        )
        assert system["valid"]
        region_cost = closed_component_cost(
            [system["region"], system["environment"]],
            system["bus_events"],
            system["projections"],
            0,
            horizon,
            product=system["product"],
        )
        assert region_cost["states_le_h"] == r6["min_stationary_states"]
        assert region_cost["state_bits"] == r6["stationary_bits"]
        assert region_cost["table_entries"] == r6["min_stationary_states"] * len(
            machine.inputs
        )
        assert system["verification"]["valid"]
        assert all(entry["valid"] for entry in system["per_initial"])


def test_collapse_exact_on_bounded_scan():
    for horizon in (2, 3):
        scan = checks.scan_two_state_one_input(horizon)
        assert scan["all_ok"]
        assert scan["rows"] == 48
        assert scan["failures"] == []


def test_collapse_scan_gap_distribution():
    scan2 = checks.scan_two_state_one_input(2)
    assert scan2["gap_distribution"] == {
        "bit_gap=0,state_gap=0,N=1,q=1,table_coincide=False": 32,
        "bit_gap=1,state_gap=1,N=2,q=1,table_coincide=True": 8,
        "bit_gap=0,state_gap=0,N=2,q=2,table_coincide=False": 8,
    }
    scan3 = checks.scan_two_state_one_input(3)
    assert scan3["gap_distribution"] == {
        "bit_gap=0,state_gap=0,N=1,q=1,table_coincide=False": 32,
        "bit_gap=1,state_gap=1,N=2,q=1,table_coincide=False": 8,
        "bit_gap=0,state_gap=0,N=2,q=2,table_coincide=False": 8,
    }


# ---------------------------------------------------------------------------
# Recovery theorem: explicit phase clock
# ---------------------------------------------------------------------------

def test_phase_clock_system_on_witnesses():
    for machine, horizon in (
        (toggle_two_phase(), 2),
        (toggle_two_phase(), 3),
        (branch_hidden_phase(), 2),
        (single_input_three_state_witness(), 2),
        (split_residual_q_achieved(), 3),
        (bit_equal_state_gap_witness(), 2),
        (chain_family(5), 5),
        (product_phase_family(2, 2), 2),
    ):
        phase = phase_clock_system(machine, horizon)
        assert phase["valid"]
        assert all(entry["valid"] for entry in phase["per_initial"])
        assert all(entry["phases_ok"] for entry in phase["per_initial"])
        assert all(entry["quiescent_at_horizon"] for entry in phase["per_initial"])
        r6 = minimum_stationary_states(machine, horizon)
        procs = [phase["region"], phase["clock"], phase["environment"]]
        region_cost = closed_component_cost(
            procs, phase["bus_events"], phase["projections"], 0, horizon,
            product=phase["product"],
        )
        clock_cost = closed_component_cost(
            procs, phase["bus_events"], phase["projections"], 1, horizon,
            product=phase["product"],
        )
        joint_cost = process_cost(phase["product"], horizon)
        assert region_cost["states_le_h"] == r6["max_classes"]
        assert region_cost["state_bits"] == r6["free_bits"]
        assert region_cost["table_entries"] == (
            r6["layered_nonterminal_nodes"] * len(machine.inputs)
        )
        assert clock_cost["states_le_h"] == horizon + 1
        assert clock_cost["state_bits"] == ceil_log2(horizon + 1)
        assert clock_cost["table_entries"] == horizon
        assert clock_cost["declared_alphabet_size"] == horizon
        assert joint_cost["states_le_h"] == r6["layered_nonterminal_nodes"] + 1
        assert joint_cost["table_entries"] == (
            r6["layered_nonterminal_nodes"] * len(machine.inputs)
        )
        assert joint_cost["state_bits"] == ceil_log2(
            r6["layered_nonterminal_nodes"] + 1
        )
        assert joint_cost["state_bits"] >= r6["stationary_bits"]
        assert (
            region_cost["state_bits"] + clock_cost["state_bits"]
            >= r6["stationary_bits"]
        )


def test_phase_clock_system_uses_explicit_phase_bus():
    machine = toggle_two_phase()
    T = 2
    region = phase_clock_region(machine, T)["process"]
    assert set(region.alphabet) == {
        (t, a, b)
        for t in range(T)
        for a in machine.inputs
        for b in machine.outputs
    }
    events, rp, cp, ep = phase_clock_bus_for(
        machine.inputs, machine.outputs, T
    )
    assert all(rp[e] == e for e in events)
    assert all(cp[e] == ("phase", e[0]) for e in events)
    assert all(ep[e] == e[1] for e in events)
    clock = clock_source(T)
    assert len(clock.states) == T + 1
    assert len(clock.transition) == T
    assert quiescent_states(clock) == (T,)
    # The clock is quiescent at T, hence the product is quiescent at T.
    phase = phase_clock_system(machine, T)
    for word, state in trace_pairs(
        phase["product"], T, initial=((0, 0, 0),)
    ):
        if len(word) == T:
            assert not enabled_events(phase["product"], state)


def test_phase_clock_branch_no_one_state_and_toggle_yes():
    bf_branch = brute_force_min_phase_region_states(
        branch_hidden_phase(), 2, max_states=1
    )
    assert bf_branch["min_states"] is None
    assert bf_branch["processes_tested"] == 256
    bf_toggle = brute_force_min_phase_region_states(
        toggle_two_phase(), 2, max_states=1
    )
    assert bf_toggle["min_states"] == 1
    bf_single = brute_force_min_phase_region_states(
        single_input_three_state_witness(), 2, max_states=1
    )
    assert bf_single["min_states"] is None
    assert bf_single["processes_tested"] == 16
    bf_chain = brute_force_min_phase_region_states(
        chain_family(3), 3, max_states=1
    )
    assert bf_chain["min_states"] == 1


def test_clock_source_lower_bound_bounded():
    res = checks.phase_source_checks()
    assert res["all_ok"]
    for entry in res["searches"]:
        assert entry["no_smaller_than_T_plus_1"]
        assert entry["min_states_found"] is None
    assert [e["processes_tested"] for e in res["searches"]] == [5, 36]
    for entry in res["constructions"]:
        assert entry["equals_T_plus_1"]
        assert entry["states_le_h"] == entry["horizon"] + 1
        assert entry["table_entries"] == entry["horizon"]
        assert entry["declared_alphabet_size"] == entry["horizon"]


def test_bare_tick_has_no_phase_information():
    res = checks.adversarial_accounting_checks()
    assert res["all_ok"]
    assert res["toggle_free_bits"] == 0
    assert res["toggle_stationary_bits"] == 1
    assert res["no_1_state_interface"] is True
    assert res["bare_tick_states"] == 1
    assert res["bare_tick_entries"] == 1
    assert res["bare_tick_state_bits"] == 0
    assert res["phase_region_alphabet"] > res["base_protocol_alphabet"]
    assert res["clock_states"] == 3
    assert res["clock_entries"] == 2


# ---------------------------------------------------------------------------
# Named witnesses and minimality
# ---------------------------------------------------------------------------

def test_witness_reports_all_relations_and_exact_values():
    rep = checks.witness_reports()
    assert rep["case_count"] == 18
    assert rep["all_ok"]
    assert rep["failures"] == []
    by_key = {(c["name"], c["horizon"]): c for c in rep["cases"]}

    toggle2 = by_key[("toggle_two_phase", 2)]
    assert toggle2["round6"]["q"] == 1
    assert toggle2["round6"]["min_stationary_states"] == 2
    assert toggle2["round6"]["free_bits"] == 0
    assert toggle2["round6"]["stationary_bits"] == 1
    assert toggle2["coincidence"] == {
        "state_bits_coincide": False,
        "state_counts_coincide": False,
        "table_entries_coincide": True,
    }
    assert toggle2["explicit_phase_clock"]["clock"]["states_le_h"] == 3
    assert toggle2["explicit_phase_clock"]["joint"]["states_le_h"] == 3

    branch2 = by_key[("branch_hidden_phase", 2)]
    assert branch2["round6"]["q"] == 2
    assert branch2["round6"]["min_stationary_states"] == 3
    assert branch2["round6"]["free_bits"] == 1
    assert branch2["round6"]["stationary_bits"] == 2
    assert branch2["explicit_phase_clock"]["region"]["table_entries"] == 6
    assert branch2["explicit_phase_clock"]["joint"]["states_le_h"] == 4

    split = by_key[("split_residual_q_achieved", 3)]
    assert split["round6"]["q"] == 3
    assert split["round6"]["min_stationary_states"] == 3
    assert split["round6"]["layered_nonterminal_nodes"] == 8
    assert split["coincidence"] == {
        "state_bits_coincide": True,
        "state_counts_coincide": True,
        "table_entries_coincide": False,
    }
    assert split["deltas"]["stationary_minus_layered_table_entries"] == -5
    assert split["explicit_phase_clock"]["joint"]["states_le_h"] == 9

    bit_equal = by_key[("bit_equal_state_gap_witness", 2)]
    assert bit_equal["round6"]["q"] == 3
    assert bit_equal["round6"]["min_stationary_states"] == 4
    assert bit_equal["round6"]["free_bits"] == 2
    assert bit_equal["round6"]["stationary_bits"] == 2
    assert bit_equal["coincidence"] == {
        "state_bits_coincide": True,
        "state_counts_coincide": False,
        "table_entries_coincide": False,
    }
    assert bit_equal["deltas"]["stationary_minus_layered_table_entries"] == -1

    chain16 = by_key[("chain_T16", 16)]
    assert chain16["round6"]["q"] == 1
    assert chain16["round6"]["min_stationary_states"] == 16
    assert chain16["round6"]["free_bits"] == 0
    assert chain16["round6"]["stationary_bits"] == 4
    assert chain16["coincidence"]["table_entries_coincide"] is True
    assert chain16["explicit_phase_clock"]["clock"]["states_le_h"] == 17
    assert chain16["explicit_phase_clock"]["joint"]["states_le_h"] == 17

    prod = by_key[("product_phase_T3_q2", 3)]
    assert prod["round6"]["q"] == 2
    assert prod["round6"]["min_stationary_states"] == 6
    assert prod["round6"]["free_bits"] == 1
    assert prod["round6"]["stationary_bits"] == 3
    assert prod["coincidence"]["table_entries_coincide"] is True


def test_minimal_witness_exhaustive_checks():
    res = checks.minimal_witness_checks()
    assert res["all_ok"]
    neg = {c["label"]: c for c in res["negative_checks"]}
    assert neg["toggle_two_phase_T2_no_1_state"]["processes_tested"] == 4
    assert neg["toggle_two_phase_T2_no_1_state"]["no_smaller"]
    assert neg["branch_hidden_phase_T2_no_<=2_state"]["processes_tested"] == 6561
    assert neg["branch_hidden_phase_T2_no_<=2_state"]["no_smaller"]
    assert neg["single_input_T2_no_<=2_state"]["processes_tested"] == 81
    assert neg["single_input_T2_no_<=2_state"]["no_smaller"]
    assert all(p["valid"] for p in res["positive_checks"])
    assert res["phase_region_checks"][0]["min_states_found"] == 1
    assert res["phase_region_checks"][1]["min_states_found"] is None
    assert res["phase_region_checks"][2]["min_states_found"] is None
    assert res["phase_region_checks"][3]["min_states_found"] == 1


# ---------------------------------------------------------------------------
# Acceptance, reproducibility, claims/notes integrity
# ---------------------------------------------------------------------------

def test_acceptance_report_all_criteria():
    acc = checks.acceptance_criteria_report()
    assert acc["all_satisfied"]
    for name, entry in acc["criteria"].items():
        assert entry["satisfied"], name
        assert entry["evidence"]
    assert acc["details"]["witness_case_count"] == 18
    assert acc["details"]["scan_h2"]["all_ok"]
    assert acc["details"]["scan_h3"]["all_ok"]
    assert acc["details"]["compositionality"]["all_ok"]
    assert acc["details"]["associativity"]["all_ok"]
    assert acc["details"]["blocking_quiescence_feedback"]["all_ok"]
    assert acc["details"]["substitutivity"]["all_ok"]
    assert acc["details"]["phase_source"]["all_ok"]


def test_manifest_and_results_hashes_and_content():
    manifest = json.loads((LANE_DIR / "manifest.json").read_text())
    results_path = LANE_DIR / "results.json"
    results = json.loads(results_path.read_text())
    assert hashlib.sha256(results_path.read_bytes()).hexdigest() == manifest[
        "results_sha256"
    ]
    for name, digest in manifest["source_sha256"].items():
        assert hashlib.sha256((LANE_DIR / name).read_bytes()).hexdigest() == digest
    assert manifest["checks"]["witness_cases"] == 18
    assert manifest["checks"]["witness_all_ok"] is True
    assert manifest["checks"]["scan_h2_rows"] == 48
    assert manifest["checks"]["scan_h3_rows"] == 48
    assert manifest["checks"]["acceptance_all_satisfied"] is True
    assert results["acceptance_criteria"]["all_satisfied"] is True
    assert results["witness_reports"]["all_ok"] is True
    assert results["bounded_scans"]["two_state_one_input_horizon2"]["all_ok"]
    assert results["bounded_scans"]["two_state_one_input_horizon3"]["all_ok"]


def test_claims_and_notes_integrity():
    notes = (LANE_DIR / "notes.md").read_text()
    assert len(notes) > 10000
    for needle in (
        "Theorem A",
        "Theorem B",
        "clock-source",
        "Acceptance criteria",
        "open risks",
        "collapse",
    ):
        assert needle.lower() in notes.lower(), needle
    claims_path = LANE_DIR / "claims.tsv"
    lines = claims_path.read_text().strip().split("\n")
    header = lines[0].split("\t")
    assert header == [
        "id",
        "claim",
        "status",
        "evidence",
        "source",
        "assumptions",
        "strongest_objection",
        "owner",
        "round",
    ]
    ids = []
    for line in lines[1:]:
        fields = line.split("\t")
        assert len(fields) == len(header), line[:80]
        assert fields[0].startswith("L1R7-C")
        assert fields[2] in {
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        }
        ids.append(fields[0])
    assert len(ids) == len(set(ids)) == 18


def test_cost_composition_entry_formula_and_projection_multiplicity():
    # Many-to-one shared projections: naive injective bound fails, exact
    # multiplicity formula holds.
    P = InterfaceProcess("P1", (0,), (0,), ("x",), {(0, "x"): 0})
    Q = InterfaceProcess("Q1", (0,), (0,), ("y",), {(0, "y"): 0})
    events = tuple(f"g{i}" for i in range(5))
    projs = [{e: "x" for e in events}, {e: "y" for e in events}]
    product = compose([P, Q], events, projs)
    assert len(product.states) == 1
    assert len(product.transition) == 5
    assert len(product.transition) > 1 * len(P.transition) + 1 * len(Q.transition)
    # Exact projection-count formula: each of 5 shared events has cnt_P=cnt_Q=1.
    m_p = 5
    m_q = 5
    assert len(product.transition) <= (
        m_p * len(Q.states) * len(P.transition)
        + m_q * len(P.states) * len(Q.transition)
    )
    # Injective/projected-only bus: equality for disjoint alphabets.
    P2 = InterfaceProcess(
        "P2", (0, 1), (0,), ("x",), {(0, "x"): 1, (1, "x"): 0}
    )
    Q2 = InterfaceProcess(
        "Q2", (0, 1, 2), (0,), ("y",), {(0, "y"): 1, (1, "y"): 1}
    )
    events2 = ("x", "y")
    projs2 = [{"x": "x"}, {"y": "y"}]
    prod2 = compose([P2, Q2], events2, projs2)
    assert len(prod2.transition) == (
        len(Q2.states) * len(P2.transition) + len(P2.states) * len(Q2.transition)
    )
    # State counts multiply; reachable bits subadditive.
    assert len(prod2.states) == len(P2.states) * len(Q2.states)
    cost_p = process_cost(P2, 3)
    cost_q = process_cost(Q2, 3)
    cost_pq = process_cost(prod2, 3)
    assert cost_pq["states_le_h"] <= cost_p["states_le_h"] * cost_q["states_le_h"]
    assert cost_pq["state_bits"] <= cost_p["state_bits"] + cost_q["state_bits"]
