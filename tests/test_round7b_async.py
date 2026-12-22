"""Tests for Round 7B lane 1: clock-free asynchronous interaction protocols.

All assertions are exact finite checks (no floating point, no randomness).
"""

from __future__ import annotations

import hashlib
import itertools
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.round7b_async import aia, core, protocols as pr
from experiments.round7b_async.checker import (
    build_results,
    ceil_log2,
)
from experiments.round7b_async.run_experiments import SOURCE_FILES


@pytest.fixture(scope="module")
def results():
    return build_results()


# ---------------------------------------------------------------------------
# Event-structure semantics
# ---------------------------------------------------------------------------

def test_poset_and_es_catalogue_counts():
    assert [len(core.all_strict_partial_orders(n)) for n in range(5)] == [1, 1, 3, 19, 219]
    assert [len(core.enumerate_hereditary_event_structures(n)) for n in range(5)] == [
        1,
        1,
        4,
        41,
        916,
    ]


def test_configurations_equal_firing_reachability_and_linear_extensions():
    es = core.make_es(4, [(0, 1), (1, 2), (1, 3)], labels=("a", "b", "c", "d"))
    cfgs = core.all_configurations(es)
    assert cfgs == core.configs_by_firing(es)
    ft = core.firing_traces(es)
    for X in cfgs:
        assert set(core.linear_extensions(es, X)) == ft[X]
    # maximal execution terminates at the whole conflict-free event set
    assert core.maximal_configurations(es) == (frozenset(range(4)),)
    assert core.trace_language(es, maximal_only=True) == {("a", "b", "c", "d")} | {
        ("a", "b", "d", "c")
    }


def test_conflict_free_vs_conflicting_maximal_configurations():
    conflict_free = core.make_es(3, [(0, 1)], labels=("a", "b", "c"))
    assert len(core.maximal_configurations(conflict_free)) == 1
    conflict = core.make_es(2, [], conflict_pairs=[(0, 1)], labels=("a", "b"))
    maxs = core.maximal_configurations(conflict)
    assert len(maxs) == 2
    assert set(maxs) == {frozenset({0}), frozenset({1})}
    # exact enumeration n <= 4: every nonempty hereditary conflict ES has >= 2
    for n in range(5):
        for es in core.enumerate_hereditary_event_structures(n):
            if es.conflicts:
                assert len(core.maximal_configurations(es)) >= 2
            else:
                assert core.maximal_configurations(es) == (frozenset(range(n)),)


def test_local_diamond_for_conflict_free_es():
    es = core.make_es(3, [(0, 1)], labels=("a", "b", "c"))
    for X in core.all_configurations(es):
        for a, b in itertools.combinations(core.enabled_events(es, X), 2):
            assert a in core.enabled_events(es, X | {b})
            assert b in core.enabled_events(es, X | {a})
            assert core.is_configuration(es, X | {a, b})


# ---------------------------------------------------------------------------
# Quotient identification / feedback well-definedness
# ---------------------------------------------------------------------------

def test_quotient_statuses_minimal_examples():
    # comparable events identified -> causal cycle (2 events minimal)
    es_order = core.make_es(2, [(0, 1)], labels=("?i", "!o"), inherit_conflicts=False)
    q = core.quotient_identify(es_order, [(0, 1)])
    assert q.status == "causal_cycle"
    assert q.cycle_witness == (0,)

    # conflicting events identified -> contradictory synchronization (2 events)
    es_conf = core.make_es(2, [], conflict_pairs=[(0, 1)], labels=("?i", "!o"))
    qc = core.quotient_identify(es_conf, [(0, 1)])
    assert qc.status == "contradictory_sync"
    assert qc.self_conflict_classes == (0,)

    # atomic concurrent events identified -> well defined one-event structure
    es_atomic = core.make_es(2, [], labels=("?i", "!o"), inherit_conflicts=False)
    qa = core.quotient_identify(es_atomic, [(0, 1)])
    assert qa.status == "well_defined"
    assert qa.es is not None and qa.es.n == 1
    assert core.saturated_config_check(es_atomic, qa.classes, qa.es)[0]

    # two-class alternating cycle with no internally comparable class: 4 events
    es_multi = core.make_es(4, [(0, 1), (2, 3)], labels=("a", "b", "c", "d"), inherit_conflicts=False)
    qm = core.quotient_identify(es_multi, [(0, 3), (1, 2)])
    assert qm.status == "causal_cycle"
    assert qm.cycle_witness == (0, 1, 0)

    # dead class via hereditary conflict closure: 3 events
    es_dead = core.make_es(
        3, [(0, 1)], conflict_pairs=[(1, 2)], labels=("a", "b", "c")
    )
    qd = core.quotient_identify(es_dead, [(0, 2)])
    assert qd.status == "dead_class"
    assert qd.inherited_self_conflict_classes == (1,)
    assert core.saturated_config_check(es_dead, qd.classes, qd.es)[0]


def test_feedback_es_zero_delay_identification():
    es_in, q_in = pr.feedback_es_identification("input_first")
    assert q_in.status == "causal_cycle"
    es_out, q_out = pr.feedback_es_identification("output_first")
    assert q_out.status == "causal_cycle"
    es_atomic, q_atomic = pr.feedback_es_identification("atomic")
    assert q_atomic.status == "well_defined"
    assert q_atomic.es is not None and q_atomic.es.n == 1
    assert core.saturated_config_check(es_atomic, q_atomic.classes, q_atomic.es)[0]


def test_quotient_identification_exhaustive_counts(results):
    q = results["quotient_identification"]
    assert q["total_es_times_partition_cases"] == 13955
    assert q["config_bijection_failures"] == 0
    assert q["status_counts"] == {
        "well_defined": 2524,
        "contradictory_sync": 3140,
        "causal_cycle": 7637,
        "dead_class": 654,
    }
    assert q["min_n_by_status"] == {
        "well_defined": 0,
        "causal_cycle": 2,
        "contradictory_sync": 2,
        "dead_class": 3,
    }
    assert q["causal_cycle_multi_class_min_n"] == 4
    assert q["causal_cycle_multi_class_cases"] == 72


# ---------------------------------------------------------------------------
# Parallel composition of event structures
# ---------------------------------------------------------------------------

def test_two_component_cycle_and_ring_witnesses(results):
    comp = results["event_structure_composition"]
    assert comp["min_causal_cycle_total_events"] == 4
    assert comp["commutativity_failures"] == 0
    assert comp["associativity_failures"] == 0
    assert comp["three_component_ring"]["pairwise_statuses"] == [
        "well_defined",
        "well_defined",
        "well_defined",
    ]
    assert comp["three_component_ring"]["total_status"] == "causal_cycle"


def test_es_composition_configuration_bijection():
    es1 = core.make_es(2, [(0, 1)], labels=("?p", "!q"), inherit_conflicts=False)
    es2 = core.make_es(2, [(0, 1)], labels=("?q", "!p"), inherit_conflicts=False)
    # cross matching closes the handshake cycle: ?p < !q in one, ?q < !p in other
    cyc = core.compose_es(es1, es2, ((0, 1), (1, 0)))
    assert cyc.quotient.status == "causal_cycle"
    # only match ?p with !p: well-defined and configs correspond
    good = core.compose_es(es1, es2, ((0, 1),))
    assert good.quotient.status == "well_defined"
    assert good.config_bijection
    assert good.quotient.es is not None
    assert good.quotient.es.n == 3


def test_lts_composition_associativity_and_sealed_ports(results):
    lts = results["lts_composition"]
    assert lts["commutativity_failures"] == 0
    assert lts["associativity_failures"] == 0
    assert lts["three_user_port_groupings_rejected"] == 2
    # direct rejection check
    A = aia.make_component("X1", (0,), 0, ("p",), (), [(0, ("?p",), 0, "r")])
    B = aia.make_component("X2", (0,), 0, (), ("p",), [(0, ("!p",), 0, "s")])
    C = aia.make_component("X3", (0,), 0, ("p",), (), [(0, ("?p",), 0, "r")])
    with pytest.raises(aia.InterfaceError):
        aia.compose(aia.compose(A, B), C)
    with pytest.raises(aia.InterfaceError):
        aia.compose(A, aia.compose(B, C))


# ---------------------------------------------------------------------------
# Backpressure buffers and partial-order bridge
# ---------------------------------------------------------------------------

def test_buffer_reachability_linear_extensions_and_invariants(results):
    rows = results["backpressure_buffers"]["buffer_rows"]
    assert len(rows) == 16
    assert results["backpressure_buffers"]["invariant_failures"] == 0
    assert results["backpressure_buffers"]["trace_equality_failures"] == 0
    assert results["backpressure_buffers"]["deadlock_states_total"] == 0
    by_key = {(r["N"], r["capacity"]): r for r in rows}
    assert by_key[(2, 1)]["reachable_states"] == 5
    assert by_key[(3, 2)]["reachable_states"] == 9
    assert by_key[(3, 2)]["poset_linear_extensions_maximal"] == 4
    assert by_key[(4, 2)]["poset_linear_extensions_maximal"] == 8
    for r in rows:
        assert r["accepting_reachable_states"] == 1
        assert r["trace_language_matches_poset"]
        if r["capacity"] >= 1:
            assert r["max_occupancy"] == min(r["N"], r["capacity"])


def test_buffer_poset_vs_lts_trace_language_direct():
    for n in (1, 2, 3):
        for k in (1, 2, 3):
            net = pr.buffer_network(n, k)
            lts_traces = aia.trace_language(net, observe_ports={"put", "get"})
            es_traces = {
                tuple((x,) for x in t)
                for t in core.trace_language(pr.buffer_poset(n, k))
            }
            assert lts_traces == es_traces


def test_capacity_separation_and_minimal_instances(results):
    checks = results["backpressure_buffers"]["capacity_separation_checks"]
    assert all(checks.values())
    assert checks["n1_cap0_forbids_done_first"]
    assert checks["n1_cap1_allows_done_first"]
    assert checks["n1_cap1_equals_cap2"]
    assert checks["n2_cap0_equals_cap1"]
    assert checks["n2_cap1_forbids_done_first"]
    assert checks["n2_cap2_allows_done_first"]


# ---------------------------------------------------------------------------
# Handshakes
# ---------------------------------------------------------------------------

def test_handshake_state_counts_residuals_and_traces(results):
    hs = results["handshake_protocols"]
    p2 = hs["phase2_toggle"]
    p4 = hs["phase4_level"]
    assert p2["reachable_product_states"] == 2
    assert p4["reachable_product_states"] == 4
    assert p2["leaf_declared_states"] == [2, 2]
    assert p4["leaf_declared_states"] == [4, 4]
    assert p2["sender_residual_classes"] == 2
    assert p4["sender_residual_classes"] == 4
    assert p2["enabled_transition_counts"] == [1]
    assert p4["enabled_transition_counts"] == [1]
    assert p2["state_kinds"] == ["active"]
    assert p4["state_kinds"] == ["active"]
    assert p2["bounded_trace_language_ok"]
    assert p4["bounded_trace_language_ok"]
    assert hs["state_comparison"]["phase2_phase_bits"] == 1
    assert hs["state_comparison"]["phase4_phase_bits"] == 2
    assert hs["state_comparison"]["phase2_wire_events_per_transfer"] == 2
    assert hs["state_comparison"]["phase4_wire_events_per_transfer"] == 4


def test_handshake_cycles_single_and_fair(results):
    for key in ("phase2_toggle", "phase4_level"):
        row = results["handshake_protocols"][key]
        assert row["simple_cycle_count"] == 1
        assert row["simple_cycles"][0]["weak_fair"]
        assert row["simple_cycles"][0]["strong_fair"]
        assert row["fair_run_classes"] == 1
        assert not row["has_weak_not_strong_run"]


# ---------------------------------------------------------------------------
# Feedback protocols
# ---------------------------------------------------------------------------

def test_feedback_zero_delay_lts_and_es(results):
    fb = results["feedback_protocols"]
    assert fb["es_zero_delay"]["input_first"]["status"] == "causal_cycle"
    assert fb["es_zero_delay"]["output_first"]["status"] == "causal_cycle"
    assert fb["es_zero_delay"]["atomic"]["status"] == "well_defined"
    assert fb["lts_zero_delay"]["seq"]["dropped_single_port_obligations"] == 2
    assert fb["lts_zero_delay"]["seq"]["closed_transitions"] == 0
    assert fb["lts_zero_delay"]["emit"]["closed_transitions"] == 0
    assert fb["lts_zero_delay"]["atomic"]["closed_transitions"] == 1
    assert fb["lts_zero_delay"]["atomic"]["statuses"] == ["active"]


def test_feedback_channel_initial_token_table(results):
    fb = results["feedback_protocols"]["lts_channel_1slot"]
    assert fb["seq_input_first_token0"]["statuses"] == ["deadlock"]
    assert fb["seq_input_first_token0"]["initial_blocked_obligations"] == 2
    assert fb["seq_input_first_token1"]["reachable_states"] == 2
    assert fb["seq_input_first_token1"]["fair_run_classes"] == 1
    assert fb["emit_output_first_token0"]["reachable_states"] == 2
    assert fb["emit_output_first_token0"]["fair_run_classes"] == 1
    assert fb["emit_output_first_token1"]["statuses"] == ["deadlock"]


# ---------------------------------------------------------------------------
# Quiescence / fairness / confluence / clock
# ---------------------------------------------------------------------------

def test_quiescence_vs_deadlock_indistinguishable(results):
    qw = results["quiescence_witness"]
    assert qw["trace_languages_equal"]
    assert qw["statuses_differ"]
    assert qw["completed_network"]["accepting_reachable"] == 1
    assert qw["deadlock_network"]["accepting_reachable"] == 0
    dead = qw["deadlock_network"]["statuses"][-1]
    assert dead["kind"] == "deadlock"
    assert "?ack" in repr(dead["blocked_leaf_obligations"])
    assert "Pf" in repr(dead["blocked_leaf_obligations"])


def test_fairness_strictness_minimality_and_composition(results):
    f = results["fairness"]
    assert f["enumerated_systems_q1_q2"] == 85
    assert f["strong_implies_weak_failures"] == 0
    assert f["weak_not_strong_min_states"] == 2
    assert f["weak_not_strong_system_count"] == 8
    assert f["weak_not_strong_witness_summary"]["has_weak_not_strong"]
    assert f["weak_unfair_witness_summary"]["has_unfair_run"]
    assert f["weak_unfair_witness_summary"]["has_weak_fair_infinite_run"]
    gf = f["global_fair_component_unfair"]
    assert gf["check_global_fair_local_unfair"]
    assert gf["local_projections"]["FA"]["weak_fair"] is False
    assert gf["local_projections"]["FB"]["weak_fair"] is True
    assert f["local_fair_implies_global"]["failures"] == 0
    assert f["local_fair_implies_global"]["run_classes_checked"] > 0


def test_fairness_protocol_witnesses_direct():
    wns = aia.fairness_summary(pr.weak_not_strong_witness())
    assert wns["has_weak_not_strong"]
    assert wns["weak_not_strong_example"] is not None
    gw = pr.global_fair_component_unfair_network()
    rep = aia.fairness_summary(gw)["reports"][0]
    assert rep.weak_fair and rep.strong_fair
    # A's transition is locally available but globally blocked forever.
    assert len(aia.state_status(gw, gw.initial)["blocked_leaf_obligations"]) >= 1
    assert aia.state_status(gw, gw.initial)["kind"] == "active"


def test_diamond_enumeration_and_race_witness(results):
    c = results["confluence_and_clock"]
    assert c["deterministic_lts_q1_to_q3_total"] == 4181
    assert c["diamond_terminating_nonunique_terminal"] == 0
    assert c["min_states_for_distinct_terminal_sinks"] == 3
    w = c["witness_distinct_terminal_sinks"]
    assert w == {"states": 3, "table": {"0:a": 1, "0:b": 2}, "diamond": False}
    assert c["min_states_diamond_false_but_unique_terminal"] == 2
    assert c["witness_diamond_false_unique_terminal"] == {
        "states": 2,
        "table": {"0:a": 1, "0:b": 1},
    }


def test_clock_recovery_rows(results):
    rows = results["confluence_and_clock"]["clock_recovery_rows"]
    assert [r["T"] for r in rows] == [1, 2, 3, 4]
    for r in rows:
        assert r["expected_prefix_trace_language_ok"]
        assert r["region_declared_states"] == 1
        assert r["reachable_network_states"] == r["T"] + 1
        assert r["unary_counter_states"] == r["T"] + 1
        assert r["unique_maximal_trace"] == [[f"tick{t}"] for t in range(r["T"])]


def test_ceil_log2_exact():
    assert [ceil_log2(n) for n in range(1, 10)] == [0, 1, 2, 2, 3, 3, 3, 3, 4]


# ---------------------------------------------------------------------------
# Results/manifest and aggregate checks
# ---------------------------------------------------------------------------

def test_all_checks_pass_and_manifest_matches(results):
    assert results["all_checks_passed"]
    assert all(results["checks"].values())
    lane_dir = ROOT / "experiments" / "round7b_async"
    results_path = lane_dir / "results.json"
    manifest_path = lane_dir / "manifest.json"
    assert results_path.exists() and manifest_path.exists()
    data = results_path.read_bytes()
    manifest = json.loads(manifest_path.read_text())
    assert manifest["results_sha256"] == hashlib.sha256(data).hexdigest()
    assert manifest["results_bytes"] == len(data)
    assert manifest["lane"] == results["lane"]
    assert set(manifest["source_sha256"]) == set(SOURCE_FILES)
    for name, digest in manifest["source_sha256"].items():
        assert hashlib.sha256((lane_dir / name).read_bytes()).hexdigest() == digest
    assert json.loads(data) == json.loads(json.dumps(results))


def test_results_has_required_sections(results):
    for key in (
        "es_theory",
        "quotient_identification",
        "event_structure_composition",
        "lts_composition",
        "backpressure_buffers",
        "handshake_protocols",
        "feedback_protocols",
        "quiescence_witness",
        "fairness",
        "confluence_and_clock",
    ):
        assert key in results
