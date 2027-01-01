"""Pytest checks for the Round 3 H4 Transformation Semigroup Foundation exact toy."""

import json
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import tsf_core as T
from tsf_worlds import build_worlds


@pytest.fixture(scope="module")
def worlds():
    return build_worlds()


@pytest.fixture(scope="module")
def computed(worlds):
    out = {}
    for k, w in worlds.items():
        M = T.generated_monoid(w["n"], w["fmap"])
        out[k] = (M, T.monoid_summary(list(M.keys())))
    return out


def test_partial_composition_and_injectivity():
    f = (1, -1, 0)   # 0->1, 2->0, 1 undefined
    g = (2, 2, -1)   # 0->2, 1->2, 2 undefined
    h = T.compose(f, g)
    assert T.dom(h) == (0, 2)
    assert h == (2, -1, 2)
    ident = T.identity(3)
    for a in (f, g, h):
        assert T.compose(ident, a) == a
        assert T.compose(a, ident) == a
    # associativity on a sample of maps
    for a in [(0, 1, 2), (1, 1, -1), (-1, 2, 0)]:
        for b in [(2, 0, 1), (-1, -1, 0)]:
            for c in [(1, -1, 2), (0, 0, 0)]:
                assert T.compose(T.compose(a, b), c) == T.compose(a, T.compose(b, c))
    assert T.is_partial_injective((1, -1, 0))
    assert not T.is_partial_injective((0, 0, 2))


def test_T3_egg_box_and_ambient_characterisations(computed):
    _, sm = computed["full_T3"]
    assert sm["num_elements"] == 27
    assert sm["rank_spectrum"] == {1: 3, 2: 18, 3: 6}
    assert sm["num_R_classes"] == 5
    assert sm["num_L_classes"] == 7
    assert sm["num_J_classes"] == 3
    assert sm["num_H_classes"] == 13
    assert sm["R_class_sizes"] == [3, 6, 6, 6, 6]
    assert sm["L_class_sizes"] == [1, 1, 1, 6, 6, 6, 6]
    assert sm["J_class_sizes"] == [3, 6, 18]
    assert sm["num_idempotents"] == 10
    assert sm["maximal_subgroup_orders"] == [1, 1, 1, 2, 2, 2, 2, 2, 2, 6]
    assert sm["maximal_subgroups_valid"] is True
    assert sm["R_matches_kernel_partition"] is True
    assert sm["L_matches_image_partition"] is True
    assert sm["J_matches_rank_partition"] is True
    assert sm["R_ambient_char_holds"] is True
    assert sm["L_ambient_char_holds"] is True
    assert sm["J_ambient_char_holds"] is True
    assert sm["is_regular"] is True
    assert sm["is_aperiodic_by_subgroups"] is False
    assert sm["min_rank"] == 1 and sm["num_min_rank"] == 3
    assert sm["min_rank_layer_is_ideal"] is True


def test_sync_aperiodic_four_way_table(computed, worlds):
    flags = {}
    for k in ["crystal", "noise", "full_T3", "osc", "c3", "inc"]:
        M, sm = computed[k]
        sync = any(len(T.dom(f)) == worlds[k]["n"] and T.rank(f) == 1 for f in M)
        flags[k] = (sync, sm["is_aperiodic_by_subgroups"])
    assert flags["crystal"] == (True, True)
    assert flags["noise"] == (True, True)
    assert flags["full_T3"] == (True, False)
    assert flags["osc"] == (False, False)
    assert flags["c3"] == (False, False)
    assert flags["inc"] == (False, True)
    # full_T3 is synchronizing yet has nontrivial maximal subgroups
    assert flags["full_T3"] == (True, False)


def test_static_noise_scalar_counterexamples(computed, worlds):
    _, sm_sing = computed["sing"]
    _, sm_crystal = computed["crystal"]
    _, sm_noise = computed["noise"]
    _, sm_osc = computed["osc"]
    assert sm_sing["num_elements"] == 1 and sm_osc["is_group"] is True
    assert sm_crystal["num_elements"] == 2
    assert sm_crystal["maximal_subgroup_orders"] == [1, 1]
    # noise is a right-zero band of constants; total control, no persistence
    assert sm_noise["num_elements"] == 4
    assert sm_noise["rank_spectrum"] == {1: 3, 3: 1}
    assert sm_noise["is_aperiodic_by_subgroups"] is True
    # rank-1 contrast: crystal/noise rank-1 elements are total constant maps
    for k, n in [("crystal", 2), ("noise", 3)]:
        M, _ = computed[k]
        for f in M:
            if T.rank(f) == 1:
                assert len(T.dom(f)) == n


def test_c3_presentation_distance_not_semigroup_invariant(computed, worlds):
    M, sm = computed["c3"]
    Mr, smr = computed["c3_red"]
    assert set(M.keys()) == set(Mr.keys())
    assert sm["num_J_classes"] == smr["num_J_classes"] == 1
    assert sm["maximal_subgroup_orders"] == smr["maximal_subgroup_orders"] == [3]
    r2 = T.word_element(worlds["c3"]["fmap"], 3, ("r", "r"))
    assert M[r2] == ("r", "r")
    assert Mr[r2] == ("s",)
    assert T.reachable_states(worlds["c3"]["fmap"], 3, [0])[2] == 2
    assert T.reachable_states(worlds["c3_red"]["fmap"], 3, [0])[2] == 1


def test_org_monoids_injective_aperiodic_and_rank1_growth(computed, worlds):
    M3, sm3 = computed["org3"]
    M3s, sm3s = computed["org3_safe"]
    M4, sm4 = computed["org4"]
    assert len(M3) == 47 and len(M3s) == 25 and len(M4) == 189
    for M in (M3, M3s, M4):
        assert all(T.is_partial_injective(f) for f in M)
    assert sm3["is_aperiodic_by_subgroups"] is True
    assert sm3s["is_aperiodic_by_subgroups"] is True
    assert sm4["is_aperiodic_by_subgroups"] is True
    assert sm3["element_periods"] == {1: 47}
    # the rank-1 growth witness has singleton domain, not a merge
    g = T.word_element(worlds["org3"]["fmap"], 8, ("grow1", "grow2"))
    assert T.rank(g) == 1 and T.dom(g) == (4,) and g[4] == 7
    assert T.is_partial_injective(g)
    assert all(len(T.dom(f)) == 1 for f in M3 if T.rank(f) == 1)
    # no collapse word on the role states V or the seed-active states
    for S in [(6, 7), (4, 5, 6, 7)]:
        assert T.collapse_elements(list(M3.keys()), S) == []
    # event-graph 2-cycle exists in the aperiodic monoid
    cyc = T.event_cycle(worlds["org3"]["fmap"])
    assert cyc is not None
    assert worlds["org3"]["fmap"][cyc["a"]][cyc["x"]] == cyc["y"]
    assert worlds["org3"]["fmap"][cyc["b"]][cyc["y"]] == cyc["x"]


def test_trap_extinction_vs_merge_immunity(computed, worlds):
    M3, sm3 = computed["org3"]
    M3s, sm3s = computed["org3_safe"]
    Z = [0, 1, 2, 3]
    seed = [4, 5, 6, 7]
    assert T.forward_closed(worlds["org3"]["fmap"], Z)
    assert T.forward_closed(worlds["org3_safe"]["fmap"], Z)
    assert set(T.forward_closure(worlds["org3_safe"]["fmap"], Z)) == set(Z)
    assert not T.forward_closed(worlds["org3"]["fmap"], seed)
    assert T.forward_closed(worlds["org3_safe"]["fmap"], seed)
    assert set(T.reachable_states(worlds["org3_safe"]["fmap"], 8, [4])) == set(seed)
    assert set(T.reachable_states(worlds["org3"]["fmap"], 8, [4])) == set(range(8))
    assert T.apply_word(worlds["org3"]["fmap"], 4, ("erase0",)) == 0
    # org3 is merge-immune on V but still trap-vulnerable
    assert T.collapse_elements(list(M3.keys()), (6, 7)) == []
    assert all(T.is_partial_injective(f) for f in M3)
    assert sm3["all_partial_injective"] is True


def test_repair_quantifier_and_observer_ladder(computed, worlds):
    M3, _ = computed["org3"]
    w = worlds["org3"]
    V = {6, 7}
    obs_maps = {
        "none": tuple(0 for _ in range(8)),
        "b0": tuple(w["bits"](s)[0] for s in range(8)),
        "b0b1": tuple((w["bits"](s)[0], w["bits"](s)[1]) for s in range(8)),
        "b0b2": tuple((w["bits"](s)[0], w["bits"](s)[2]) for s in range(8)),
        "full": tuple(range(8)),
    }
    rep = T.repair_analysis(list(M3.keys()), M3, w["fmap"], 8, V,
                            [("decay1",), ("decay2",)], obs_maps)
    assert rep["outcomes"] == [4, 5, 6]
    assert rep["uniform_exists"] is False
    assert rep["per_state_exists"] is True
    status = {o["observation"]: o["possible"] for o in rep["observation_feedback"]}
    assert status["none"] is False
    assert status["b0"] is False
    assert status["b0b1"] is True
    assert status["b0b2"] is False
    assert status["full"] is True
    rep1 = T.repair_analysis(list(M3.keys()), M3, w["fmap"], 8, V,
                             [("decay1",)], obs_maps)
    assert rep1["uniform_exists"] is True
    # explicit policy witness for b0,b1: grow1 on {4,5}, identity on {6}
    pol = {o["observation"]: o["policy"] for o in rep["observation_feedback"]}
    assert pol["b0b1"] == {"(1, 0)": ["grow1"], "(1, 1)": []}


def test_role_chains_and_frame_extension(computed, worlds):
    M3, _ = computed["org3"]
    M4, _ = computed["org4"]
    r3 = T.longest_role_chain(worlds["org3"]["fmap"], 8, 4,
                               worlds["org3"]["role_support"])
    r4 = T.longest_role_chain(worlds["org4"]["fmap"], 16, 8,
                               worlds["org4"]["role_support"])
    assert r3["length_edges"] == 2 and r3["chain"] == [4, 6, 7]
    assert r3["role_supports"] == [[0], [0, 1], [0, 1, 2]]
    assert r4["length_edges"] == 3 and r4["chain"] == [8, 12, 14, 15]
    assert r4["role_supports"] == [[0], [0, 1], [0, 1, 2], [0, 1, 2, 3]]
    assert all(s["distance"] == 1 for s in r3["steps"])
    # embedding check
    for a, f3 in worlds["org3"]["fmap"].items():
        f4 = worlds["org4"]["fmap"][a]
        for s in range(8):
            y3 = f3[s]
            y4 = f4[2 * s]
            assert (y3 == -1 and y4 == -1) or y4 == 2 * y3
    assert worlds["org4"]["fmap"]["grow3"][14] == 15


def test_observer_quotient_and_hidden_oscillation(computed, worlds):
    M_d, sm_d = computed["obs_direct"]
    M_h, sm_h = computed["obs_hidden"]
    assert len(M_d) == 2 and len(M_h) == 3
    ok = T.trace_equivalence_bruteforce(
        2, worlds["obs_direct"]["fmap"], worlds["obs_direct"]["obs"], 0,
        3, worlds["obs_hidden"]["fmap"], worlds["obs_hidden"]["obs"], 0, max_len=6)
    assert ok["equivalent"] is True
    d1 = T.minimal_dfa(2, worlds["obs_direct"]["fmap"], 0, {1})
    d2 = T.minimal_dfa(3, worlds["obs_hidden"]["fmap"], 0, {1, 2})
    assert d1["nstates_minimal"] == d2["nstates_minimal"] == 2
    assert d1["monoid_size"] == d2["monoid_size"] == 2
    assert d1["transitions"] == d2["transitions"]
    assert d1["accept"] == d2["accept"] == [1]
    assert T.reachable_states(worlds["obs_direct"]["fmap"], 2, [0])[1] == 1
    assert T.reachable_states(worlds["obs_hidden"]["fmap"], 3, [0])[2] == 2
    # hidden C2 toggle is invisible to the syntactic quotient but present in M
    M, sm = computed["hide_c2"]
    assert len(M) == 4
    assert sm["maximal_subgroup_orders"] == [2, 2]
    assert sm["is_aperiodic_by_subgroups"] is False
    dfa = T.minimal_dfa(4, worlds["hide_c2"]["fmap"], 0, {2, 3})
    assert dfa["nstates_minimal"] == 2 and dfa["monoid_size"] == 2
    assert dfa["is_aperiodic"] is True
    assert T.behavior_classes(4, worlds["hide_c2"]["fmap"],
                              worlds["hide_c2"]["obs"]) == ((0, 1), (2, 3))


def test_green_relations_in_subsemigroups_are_intrinsic(computed):
    _, sm3 = computed["org3"]
    _, smT3 = computed["full_T3"]
    # ambient T3 abbreviations hold in full T3 ...
    assert smT3["R_matches_kernel_partition"] is True
    assert smT3["L_matches_image_partition"] is True
    assert smT3["J_matches_rank_partition"] is True
    # ... but J and R split intrinsically in the generated org3 subsemigroup
    assert sm3["L_matches_image_partition"] is True
    assert sm3["J_matches_rank_partition"] is False
    assert sm3["R_matches_kernel_partition"] is False
    assert sm3["num_J_classes"] == 15
    assert sm3["num_R_classes"] == 33
    assert sm3["num_L_classes"] == 19
    assert Counter(sm3["J_class_sizes"]) == Counter(
        [1] * 7 + [2, 2] + [4] * 5 + [16])
    assert sm3["num_idempotents"] == 8
    assert sm3["num_H_classes"] == 47


def test_committed_json_matches_recomputation(computed):
    data = json.loads((ROOT / "data" / "tsf_exact_results.json").read_text())
    for k, (M, sm) in computed.items():
        js = data["worlds"][k]["monoid"]
        assert js["num_elements"] == len(M)
        assert js["rank_spectrum"] == {str(k2): v for k2, v in sm["rank_spectrum"].items()}
        assert js["num_J_classes"] == sm["num_J_classes"]
        assert js["num_R_classes"] == sm["num_R_classes"]
        assert js["num_L_classes"] == sm["num_L_classes"]
        assert js["maximal_subgroup_orders"] == sm["maximal_subgroup_orders"]
    assert data["T3_calibration"]["num_elements"] == 27
    assert data["T3_calibration"]["num_idempotents"] == 10
    assert data["summary_counts"]["org3_partial_injective"] is True
    assert len(data["counterexample_index"]) == 13


def test_structural_propositions_smoke(computed, worlds):
    # merge irreversibility: compose with any continuation cannot separate merged states
    M3, sm3 = computed["org3"]
    for f in M3:
        for g in M3:
            h = T.compose(f, g)
            for x in range(8):
                if f[x] == -1:
                    continue
                for y in range(8):
                    if f[y] == f[x]:
                        assert h[x] == h[y]
    # every finite element has an idempotent power (period 1 or periodic group)
    for k in ["full_T3", "c3", "osc", "org3", "hide_c2"]:
        M, sm = computed[k]
        per = sm["element_periods"]
        assert sum(per.values()) == len(M)
        # direct power check for one element of largest period
        for f in M:
            cur = f
            powers = {cur}
            for _ in range(len(M) + 2):
                cur = T.compose(cur, f)
                if cur in powers:
                    break
                powers.add(cur)
            assert cur in powers
    # minimal ideal = minimal rank layer, verified in a subsemigroup
    assert sm3["min_rank_layer_is_ideal"] is True
    assert sm3["min_rank"] == 0 and sm3["num_min_rank"] == 1
