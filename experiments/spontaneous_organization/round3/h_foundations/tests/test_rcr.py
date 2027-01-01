"""Regression tests for the H3 Reservoir-Closure Rewriting (RCR) foundation."""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

import rcr_core as core  # noqa: E402
import run_rcr  # noqa: E402


def load_data():
    return json.loads((ROOT / "data" / "rcr_exact_results.json").read_text())


def test_world_library_size_and_names():
    data = load_data()
    assert data["world_count"] == 18
    assert data["world_names"] == sorted(data["worlds"])
    assert len(data["world_names"]) == 18


def test_w_osc_minimal_active_oscillator():
    W = core.build_worlds()["W_osc"]
    assert [list(q) for q in W.minimal_subsets(W.all_traps())] == [["a", "b"]]
    assert [list(q) for q in W.minimal_subsets(W.all_siphons())] == [["a", "b"]]
    assert [r["support"] for r in W.p_invariant_supports()] == [["a", "b"]]
    assert all(W.check_p_invariant({p: r["weights"][p] for p in r["support"]})
               for r in W.p_invariant_supports())
    reach = W.reachable_graph()
    assert reach["status"] == "complete"
    assert reach["num_states"] == 2
    cyc = W.cycle_profile({"a": 1}, ["r1", "r2"])
    assert cyc["periodic"] and cyc["weak_fair"] and cyc["strong_fair"]
    assert cyc["nondegenerate"] and cyc["marking_changes"] == 2


def test_static_and_noise_controls():
    worlds = core.build_worlds()
    static = worlds["W_static"]
    noise = worlds["W_noise"]
    # Both have a marked trap and a P-invariant on the single place.
    assert [list(q) for q in static.minimal_subsets(static.all_traps())] == [["c"]]
    assert [r["support"] for r in static.p_invariant_supports()] == [["c"]]
    assert [list(q) for q in noise.minimal_subsets(noise.all_traps())] == [["a"]]
    assert [r["support"] for r in noise.p_invariant_supports()] == [["a"]]
    # Static has no enabled event and no infinite behavior; noise has active
    # events but a fair cycle whose marking never changes.
    assert static.reachable_graph()["edges"] == []
    cyc = noise.cycle_profile({"a": 1}, ["e1", "e2"])
    assert cyc["periodic"] and cyc["weak_fair"] and cyc["strong_fair"]
    assert cyc["nondegenerate"] is False and cyc["marking_changes"] == 0


def test_vanish_and_die_extinction():
    worlds = core.build_worlds()
    vanish = worlds["W_vanish"]
    assert vanish.all_traps() == []
    assert [list(q) for q in vanish.minimal_subsets(vanish.all_siphons())] == [["a"]]
    assert vanish.p_invariant_supports() == []
    assert vanish.reachable_graph()["num_states"] == 2
    terminal = vanish.reachable_graph()["terminal_sccs"]
    assert len(terminal) == 1
    assert vanish.dict_to_tuple(vanish.reachable_graph()["states"][terminal[0][0]]) == (0,)

    die = worlds["W_die"]
    assert [list(q) for q in die.minimal_subsets(die.all_traps())] == [["b"]]
    assert die.marked(("b",)) is False
    assert [r["support"] for r in die.p_invariant_supports()] == [["a", "b"]]
    reach = die.reachable_graph()
    assert reach["num_states"] == 2
    term_states = [die.dict_to_tuple(reach["states"][i]) for i in reach["terminal_sccs"][0]]
    assert term_states == [(0, 1)]
    # {a} (a siphon) is marked initially and emptied irreversibly.
    assert die.is_siphon(("a",))
    assert die.marked(("a",)) and not die.marked(("a",), (0, 1))


def test_seed_gap_empty_siphon_grounding_gap():
    W = core.build_worlds()["W_seed_gap"]
    Q = ("a", "b")
    assert W.is_trap(Q) and W.is_siphon(Q)
    assert W.marked(Q) is False
    # {a,b} is a P-invariant support and structurally self-contained/flux-closed,
    # yet an initial empty siphon, hence unreachable.
    assert ["a", "b"] in [r["support"] for r in W.p_invariant_supports()]
    reach = W.reachable_graph()
    assert reach["num_states"] == 1
    m = W.dict_to_tuple(reach["states"][0])
    assert m == W.m0
    assert W.marked(Q, m) is False
    assert [list(q) for q in W.minimal_subsets(W.all_traps())] == [["c"], ["a", "b"]]


def test_w_fair_weak_vs_strong_fairness():
    W = core.build_worlds()["W_fair"]
    assert [list(q) for q in W.minimal_subsets(W.all_traps())] == [["a", "b", "c"]]
    weak_cyc = W.cycle_profile({"a": 1}, ["r1", "r2"])
    assert weak_cyc["periodic"] and weak_cyc["weak_fair"] and not weak_cyc["strong_fair"]
    assert "r3" in weak_cyc["enabled_union"] and weak_cyc["fired_events"] == ["r1", "r2"]
    alt = W.cycle_profile({"a": 1}, ["r3", "r4"])
    assert alt["weak_fair"] and not alt["strong_fair"] and alt["nondegenerate"]
    # Every infinite r3-avoiding run eventually cycles through a state enabling r3.
    reach = W.reachable_graph()
    assert reach["num_states"] == 3
    assert len(reach["terminal_sccs"]) == 1
    assert len(reach["terminal_sccs"][0]) == 3


def test_w_generate_generativity_and_fairness():
    W = core.build_worlds()["W_generate"]
    assert [list(q) for q in W.minimal_subsets(W.all_traps())] == [["a", "b"], ["c", "d"]]
    assert [list(q) for q in W.minimal_subsets(W.all_siphons())] == [["a", "b"]]
    assert [r["support"] for r in W.p_invariant_supports()] == [["a", "b", "c", "d"]]
    reach = W.reachable_graph()
    assert reach["status"] == "complete" and reach["num_states"] == 7
    assert len(reach["terminal_sccs"]) == 1 and len(reach["terminal_sccs"][0]) == 4
    weak_cyc = W.cycle_profile({"a": 2}, ["r1", "r2"])
    assert weak_cyc["weak_fair"] and not weak_cyc["strong_fair"]
    assert "g" in weak_cyc["enabled_union"] and "g" not in weak_cyc["fired_events"]
    # generative word r1 then g marks Q'={c,d} while Q={a,b} remains marked
    m = W.fire(W.fire(W.m0, "r1"), "g")
    assert W.marked(("a", "b"), m)
    assert W.marked(("c", "d"), m)
    assert W.tuple_to_dict(m) == {"a": 1, "c": 1}
    # Ablating Q tokens makes Q' unreachable
    W2 = core.World("ablated", W.places, W.events, {"a": 0})
    assert all(not W2.marked(("c", "d"), m2)
               for m2 in [W2.dict_to_tuple(d) for d in W2.reachable_graph()["states"]])


def test_state_equation_not_sufficient():
    W = core.build_worlds()["W_state_gap"]
    target = {"x": 1, "y": 1, "r": 1}
    wit = W.state_equation_witness(target, {"t1": 1, "t2": 1})
    assert wit["satisfies_state_equation"] is True
    assert wit["computed"] == target
    reach = W.reachable_graph()
    assert reach["num_states"] == 1
    assert W.dict_to_tuple(reach["states"][0]) == W.m0
    assert W.dict_to_tuple(target) not in {
        W.dict_to_tuple(d) for d in reach["states"]
    }


def test_common_trap_siphon_without_pinv():
    W = core.build_worlds()["W_common_no_pinv"]
    Q = ("x", "y")
    assert W.is_trap(Q) and W.is_siphon(Q) and W.marked(Q)
    supports = [r["support"] for r in W.p_invariant_supports()]
    assert supports == [["s"]]
    assert Q not in [tuple(s) for s in supports]
    # Direct linear obstruction: positive (u,v) would require v=2u and u=2v.
    for u in range(0, 5):
        for v in range(0, 5):
            if u == 0 and v == 0:
                continue
            assert not (2 * u - v == 0 and -u + 2 * v == 0)
    cert = core.structural_certificates(W)
    assert cert["structural_checks"]["pinvariant_support_is_trap_and_siphon"]
    assert ["x", "y"] in cert["structural_checks"]["trap_and_siphon_but_not_pinv_support"]


def test_intersection_not_closed_for_traps_and_siphons():
    worlds = core.build_worlds()
    wt = worlds["W_trap_intersection"]
    assert wt.is_trap(("x", "a")) and wt.is_trap(("x", "b"))
    assert not wt.is_trap(("x",))
    ws = worlds["W_siphon_intersection"]
    assert ws.is_siphon(("x", "a")) and ws.is_siphon(("x", "b"))
    assert not ws.is_siphon(("x",))
    # Union closure holds
    assert wt.is_trap(("a", "b"))
    assert ws.is_siphon(("a", "b"))


def test_product_closure_and_trap_independent():
    worlds = core.build_worlds()
    wpc = worlds["W_product_closed_not_trap"]
    Q = ("a", "b")
    assert wpc.product_closed(Q) is True
    assert wpc.is_trap(Q) is False
    assert wpc.is_siphon(Q) is True
    assert wpc.marked(Q)
    wtp = worlds["W_add_preserves"]
    assert wtp.is_trap(Q) is True
    assert wtp.product_closed(Q) is False
    assert wtp.is_siphon(Q) is True


def test_trap_and_siphon_independent():
    worlds = core.build_worlds()
    wts = worlds["W_trap_not_siphon"]
    Q = ("a", "b")
    assert wts.is_trap(Q) and not wts.is_siphon(Q) and wts.marked(Q)
    wst = worlds["W_siph_not_trap"]
    assert wst.is_siphon(Q) and not wst.is_trap(Q) and wst.marked(Q)
    # {a,b} empties after out and stays empty
    m_out = wst.fire(wst.m0, "out")
    assert not wst.marked(Q, m_out)
    assert set(wst.successors(m_out)) == set()


def test_interaction_extension_table():
    data = load_data()
    ext = data["extension_checks_from_W_osc"]
    assert ext["baseline"] == {"trap": True, "siphon": True, "product_closed": True}
    grow = ext["added_events"]["grow_a_to_a_plus_c"]
    assert grow["trap_after"] is True and grow["siphon_after"] is True
    assert grow["product_closed_after"] is False
    leak = ext["added_events"]["leak_a_to_c"]
    assert leak["trap_after"] is False and leak["siphon_after"] is True
    assert leak["product_closed_after"] is False
    src = ext["added_events"]["source_s_to_a"]
    assert src["trap_after"] is True and src["siphon_after"] is False
    assert src["product_closed_after"] is True


def test_latent_persistence_trap_not_necessary():
    data = load_data()
    lp = data["latent_persistence"]
    assert lp["place_p_marked_in_all_reachable"] is True
    assert lp["singleton_p_is_trap"] is False
    assert lp["marked_minimal_traps"] == []
    assert lp["reachable_states"] == [{"p": 1}]


def test_directed_accessibility_and_turnover_counts():
    data = load_data()
    acc = data["directed_accessibility"]
    assert acc["W_die_a_to_b"]["shortest_distance"] == 1
    assert acc["W_die_b_to_a"]["shortest_distance"] is None
    assert acc["W_generate_m0_to_Q2_marked_a1_c1"]["shortest_distance"] == 2
    assert acc["W_generate_from_a1_c1_back_to_m0"]["shortest_distance"] is None
    assert acc["W_seed_gap_m0_to_a"]["shortest_distance"] is None
    assert acc["W_fair_a_to_c"]["shortest_distance"] == 1
    assert acc["W_fair_c_to_b"]["shortest_distance"] == 2


def test_minimal_single_token_enumeration():
    data = load_data()
    me = data["minimal_single_token_enumeration"]
    assert me["total_worlds"] == 24
    active = me["active_marking_changing_worlds"]
    assert len(active) == 2
    assert all(a["places"] == ["a", "b"] for a in active)
    assert all(sorted(tuple(e) for e in a["events"]) == [("a", "b"), ("b", "a")] for a in active)
    # these two are the two labelings of the same up-to-relabeling oscillator
    assert {a["m0"] for a in active} == {"a", "b"}


def test_all_worlds_structural_theorem_flags_and_no_invariant_errors():
    worlds = core.build_worlds()
    for name, W in worlds.items():
        cert = core.structural_certificates(W)
        sc = cert["structural_checks"]
        assert sc["traps_union_closed"] is True, name
        assert sc["siphons_union_closed"] is True, name
        assert sc["every_siphon_contains_unique_maximal_trap"] is True, name
        assert sc["pinvariant_support_is_trap_and_siphon"] is True, name


def test_committed_json_matches_generator():
    on_disk = json.loads((ROOT / "data" / "rcr_exact_results.json").read_text())
    recomputed = run_rcr.collect()
    assert json.dumps(on_disk, sort_keys=True) == json.dumps(recomputed, sort_keys=True)


def test_independent_verifier_passes():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "verify_rcr.py")],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
    )
    assert proc.returncode == 0, proc.stderr
    assert "ALL CHECKS PASSED" in proc.stdout
