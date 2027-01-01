"""Exact tests for the L2 foliations experiment."""

from __future__ import annotations

import json
import sys
from pathlib import Path

LANE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LANE))

import l2_foliations as l2  # noqa: E402


RESULTS = json.loads((LANE / "results.json").read_text(encoding="utf-8"))


def test_results_json_matches_exact_rebuild():
    assert RESULTS == l2.build_results()


def test_linear_extensions_and_order_recovery():
    expected = {
        "diamond": 2,
        "n_poset": 5,
        "two_chains": 6,
        "v_poset": 2,
        "antichain2": 2,
        "single_event": 1,
    }
    for name, count in expected.items():
        inv = RESULTS["examples"][name]["invariants"]
        assert inv["num_linear_extensions"] == count
        assert inv["linear_extension_intersection_equals_causal_order"] is True
        le = frozenset(tuple(r) for r in RESULTS["examples"][name]["relations"])
        inter = frozenset(tuple(p) for p in inv["intersection_of_linear_extensions"])
        assert inter == le
    assert RESULTS["checks"]["all_linear_extension_intersections_recover_causal_order"]


def test_diamond_foliations_and_retiming():
    d = RESULTS["examples"]["diamond"]
    assert d["strict_layering_stats"]["num_foliations"] == 3
    assert d["strict_layering_stats"]["simultaneous_pair_counts"] == [0, 1]
    cp = d["cover_preserving_layering_stats"]
    assert cp["num_foliations"] == 1
    assert cp["simultaneous_pairs_always"] == [["b", "c"]]
    # No comparable pair is ever simultaneous in any strict layering.
    assert RESULTS["checks"]["no_comparable_pair_simultaneous_in_any_strict_layering"]
    r = RESULTS["retiming"]["diamond"]
    assert r["same_causal_order"] is True
    assert r["sync_and_seq_induce_same_foliation"] is False
    assert r["sync_and_reparameterised_induce_same_foliation"] is True
    assert r["simultaneous_pairs_sync"] == 1
    assert r["simultaneous_pairs_seq"] == 0
    assert r["num_slices_sync"] == 3
    assert r["num_slices_seq"] == 4
    assert r["linear_extensions_count_unchanged"] == 2


def test_n_poset_hidden_extended_link():
    n = RESULTS["examples"]["n_poset"]
    assert n["invariants"]["num_linear_extensions"] == 5
    hidden = RESULTS["spurious_and_hidden"]["n_poset_hidden_extended_link"]
    assert hidden["slice"] == ["a", "b"]
    assert hidden["is_maximal_antichain"] is True
    assert hidden["is_cutset_meets_every_maximal_chain"] is False
    assert hidden["bypassing_maximal_chain"] == [["x", "y"]]
    assert hidden["covers_skipping_the_slice"] == [
        {
            "cover": ["x", "y"],
            "layering": [["x"], ["a", "b"], ["y"]],
            "level_gap": 2,
        }
    ]
    assert hidden["appears_as_layer_in_strict_layering"] is True
    assert hidden["appears_as_layer_in_cover_preserving_layering"] is False
    # The unique cover-preserving layering of the N poset places x with b and a with y.
    assert hidden["cover_preserving_foliations"] == [[["b", "x"], ["a", "y"]]]
    assert n["invariants"]["maximal_antichains_not_meeting_every_maximal_chain"] == [["a", "b"]]
    assert RESULTS["examples"]["diamond"]["invariants"]["maximal_antichains_not_meeting_every_maximal_chain"] == []


def test_two_chains_spurious_synchronous_object():
    tc = RESULTS["examples"]["two_chains"]
    assert tc["invariants"]["num_linear_extensions"] == 6
    assert tc["invariants"]["num_order_ideals"] == 9
    assert tc["strict_layering_stats"]["num_foliations"] == 13
    assert tc["strict_layering_stats"]["simultaneous_pair_counts"] == [0, 1, 2]
    cp = tc["cover_preserving_layering_stats"]
    assert cp["num_foliations"] == 5
    assert cp["simultaneous_pair_counts"] == [0, 1, 2]
    sp = RESULTS["spurious_and_hidden"]["two_chains_spurious_synchronous_object"]
    assert sp["cross_causal_relations"] == []
    assert sp["synchronous_foliation"] == [["a0", "b0"], ["a1", "b1"]]
    assert sp["sequential_foliation"] == [["a0"], ["a1"], ["b0"], ["b1"]]
    assert sp["synchronous_foliation_is_cover_preserving"] is True
    assert sp["sequential_foliation_is_cover_preserving"] is True
    assert sp["paired_object_present_in_synchronous"] is True
    assert sp["paired_object_present_in_sequential"] is False
    # Three retimings of the same causal order: 2, 3, 4 slices; 2, 1, 0 simultaneous pairs.
    clocks = RESULTS["retiming"]["two_chains"]
    assert clocks["synchronous"]["num_slices"] == 2
    assert clocks["synchronous"]["num_simultaneous_pairs"] == 2
    assert clocks["staggered_a1_with_b0"]["num_slices"] == 3
    assert clocks["staggered_a1_with_b0"]["num_simultaneous_pairs"] == 1
    assert clocks["sequential_a_then_b"]["num_slices"] == 4
    assert clocks["sequential_a_then_b"]["num_simultaneous_pairs"] == 0


def test_conflict_boundary_spurious_state():
    cb = RESULTS["spurious_and_hidden"]["conflict_boundary_spurious_state"]
    assert cb["configurations"] == [[], ["r"], ["a", "r"], ["b", "r"]]
    assert cb["configuration_antichain_slice_pair_a_b_present"] is False
    assert cb["naive_underlying_dag_linear_extensions"] == [["r", "a", "b"], ["r", "b", "a"]]
    assert cb["naive_underlying_dag_num_strict_layerings"] == 3
    assert cb["naive_layerings_containing_conflicting_slice"] == [[["r"], ["a", "b"]]]
    run_exts = sorted(
        tuple(tuple(x) for x in run["linear_extensions"])
        for run in cb["conflict_aware_runs"]
    )
    assert run_exts == [(("r", "a"),), (("r", "b"),)]


def test_subdivision_counts_and_preserved_invariants():
    sub = RESULTS["subdivision"]
    a = sub["antichain2_to_subdivided_e"]
    assert a["base"]["num_events"] == 2 and a["subdivided"]["num_events"] == 3
    assert a["base"]["num_linear_extensions"] == 2 and a["subdivided"]["num_linear_extensions"] == 3
    assert a["base"]["height"] == 1 and a["subdivided"]["height"] == 2
    assert a["base"]["width"] == 2 and a["subdivided"]["width"] == 2
    assert a["base"]["num_order_ideals"] == 4 and a["subdivided"]["num_order_ideals"] == 6
    assert a["base"]["order_complex_betti_Q"]["beta_0"] == 2
    assert a["subdivided"]["order_complex_betti_Q"]["beta_0"] == 2
    assert a["base"]["num_strict_layerings"] == 3 and a["subdivided"]["num_strict_layerings"] == 5
    assert a["base"]["num_cover_preserving_layerings"] == 3
    assert a["subdivided"]["num_cover_preserving_layerings"] == 4

    sc = sub["single_event_bounded_chain_subdivision"]
    assert sc["base"]["order_complex_betti_Q"]["beta_0"] == 1
    assert sc["subdivided"]["order_complex_betti_Q"]["beta_0"] == 1
    assert sc["base"]["num_linear_extensions"] == 1 and sc["subdivided"]["num_linear_extensions"] == 1
    assert sc["base"]["height"] == 1 and sc["subdivided"]["height"] == 2
    assert sc["base"]["num_order_ideals"] == 2 and sc["subdivided"]["num_order_ideals"] == 3

    sa = sub["single_event_unbounded_antichain_refinement"]
    assert sa["order_complex_betti_Q_base"]["beta_0"] == 1
    assert sa["order_complex_betti_Q_subdivided"]["beta_0"] == 2
    assert sa["homotopy_preserved"] is False

    v = sub["v_poset_bounded_chain_subdivision"]
    assert v["macro_matches_base_order"] is True
    assert v["base"]["num_linear_extensions"] == 2 and v["subdivided"]["num_linear_extensions"] == 3
    assert v["base"]["height"] == 2 and v["subdivided"]["height"] == 3
    assert v["base"]["width"] == 2 and v["subdivided"]["width"] == 2
    assert v["base"]["num_order_ideals"] == 5 and v["subdivided"]["num_order_ideals"] == 7
    assert v["base"]["order_complex_betti_Q"]["beta_0"] == 1
    assert v["subdivided"]["order_complex_betti_Q"]["beta_0"] == 1
    assert v["subdivided"]["order_complex_betti_Q"]["beta_1"] == 0


def test_layering_soundness_and_cover_subset():
    assert RESULTS["checks"]["every_strict_layering_refines_to_only_linear_extensions"]
    assert RESULTS["checks"]["cover_preserving_layerings_are_a_subset_of_strict_layerings"]
    # Every linear extension induces a strict all-singleton layering.
    # Direct library check: every linear extension induces a strict singleton layering.
    for name in RESULTS["examples"]:
        p = {
            "name": name,
            "elements": tuple(RESULTS["examples"][name]["elements"]),
            "le": frozenset(tuple(r) for r in RESULTS["examples"][name]["relations"]),
        }
        singleton_layerings = {tuple(frozenset([e]) for e in ext) for ext in l2.linear_extensions(p)}
        assert singleton_layerings <= set(l2.strict_layerings(p))
