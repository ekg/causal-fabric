"""Exact acceptance tests for Lane B Team 1 scheduler-information prototype."""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import scheduler_info as si  # noqa: E402
import run_prototype as rp  # noqa: E402


def F(x) -> Fraction:
    return Fraction(str(x))


@pytest.fixture(scope="module")
def results():
    return json.loads((DATA / "results.json").read_text())


@pytest.fixture(scope="module")
def walks():
    return json.loads((DATA / "fairness_walks.json").read_text())


def test_stage1_calibration_counts_reproduced():
    for graph, expected in {"path": (80, 10, 160, 35), "cycle": (256, 26, 624, 212)}.items():
        ctx = si.make_world(graph)
        w, ini, goal, nd = ctx["world"], ctx["initial"], ctx["goal"], ctx["non_disrupt"]
        recs5 = si.enumerate_enabled_words(w, ini, 5, nd)
        recs6 = si.enumerate_enabled_words(w, ini, 6, nd)
        assert len(recs5) == expected[0]
        assert sum(1 for _wd, st in recs5 if goal(st)) == expected[1]
        assert len(recs6) == expected[2]
        assert sum(1 for _wd, st in recs6 if goal(st)) == expected[3]
        # All length-6 disruption-free words are terminal; no length-5 word is terminal.
        assert all(len(si.enabled_actions(w, st, nd)) == 0 for _wd, st in recs6)
        assert all(len(si.enabled_actions(w, st, nd)) > 0 for _wd, st in recs5)


def test_disruption_free_policy_rarities_exact():
    expected = {
        ("path", 5): ("80", "1/8", "1/8", "1/8"),
        ("path", 6): ("160", "7/32", "7/32", "7/32"),
        ("cycle", 5): ("256", "13/128", "13/128", "13/128"),
        ("cycle", 6): ("624", "53/156", "11/32", "11/32"),
    }
    for (graph, length), (words, p_uh, p_ue, p_us) in expected.items():
        ctx = si.make_world(graph)
        s = si.finite_horizon_policy_stats(
            ctx["world"], ctx["initial"], ctx["goal"], length, ctx["non_disrupt"]
        )
        assert str(s["total_legal_words"]) == words
        assert s["P_UH_final"] == p_uh
        assert s["P_UE_final"] == p_ue
        assert s["P_US_final"] == p_us
        assert s["goal_final_words"] == s["goal_hit_words"]
        assert s["goal_is_monotone_for_these_actions"] is True


def test_full_action_finite_horizon_exact():
    expected = {
        ("path", 5): (20942, 10, 10, "5/10471", "433/2240000", "5/629856"),
        ("path", 6): (165233, 275, 225, "275/165233", "790967/1254400000", "73/2834352"),
        ("cycle", 5): (22960, 26, 26, "13/11480", "13/35000", "13/629856"),
        ("cycle", 6): (194861, 836, 706, "836/194861", "19829/14700000", "773/11337408"),
    }
    for (graph, length), (words, hit, final, p_uh, p_ue, p_us) in expected.items():
        ctx = si.make_world(graph)
        s = si.finite_horizon_policy_stats(
            ctx["world"], ctx["initial"], ctx["goal"], length, ctx["actions"]
        )
        assert s["total_legal_words"] == words
        assert s["goal_hit_words"] == hit
        assert s["goal_final_words"] == final
        assert s["P_UH_hit"] == p_uh
        assert s["P_UE_hit"] == p_ue
        assert s["P_US_hit"] == p_us
        assert s["goal_is_monotone_for_these_actions"] is (hit == final)


def test_per_word_uniform_sites_equals_uniform_events_disruption_free():
    for graph in ("path", "cycle"):
        ctx = si.make_world(graph)
        w, ini, nd = ctx["world"], ctx["initial"], ctx["non_disrupt"]
        for length in (5, 6):
            recs = si.enumerate_enabled_words(w, ini, length, nd)
            for word, _st in recs:
                state = ini
                p_site = Fraction(1)
                bd = si.branch_data(w, ini, word, nd)
                for a in word:
                    en = si.enabled_actions(w, state, nd)
                    by_site = {}
                    for e in en:
                        by_site.setdefault(si.site_of(e), []).append(e)
                    p_site *= Fraction(1, len(by_site) * len(by_site[si.site_of(a)]))
                    state = si.apply_event(w, state, a)  # type: ignore[assignment]
                assert p_site == Fraction(1, bd["product"])


def test_trace_classes_and_causal_equivalence_exact():
    expected = {
        ("path", 5): (32, 4, {1: 16, 4: 16}, True, 16),
        ("path", 6): (32, 7, {5: 32}, True, 32),
        ("cycle", 5): (80, 9, {1: 32, 4: 32, 6: 16}, True, 0),
        ("cycle", 6): (184, 63, {1: 64, 4: 80, 6: 40}, False, 0),
    }
    for (graph, length), (classes, goal_classes, sizes, bijection, varying) in expected.items():
        ctx = si.make_world(graph)
        t = si.trace_analysis(
            ctx["world"], ctx["initial"], ctx["goal"], length, ctx["non_disrupt"]
        )
        assert t["trace_class_count"] == classes
        assert t["goal_trace_class_count"] == goal_classes
        assert t["class_sizes_histogram"] == sizes
        assert t["class_endpoint_bijection"] is bijection
        assert t["classes_with_varying_I"] == varying
        assert t["swap_checks"] > 0
    # Exact endpoint counts: path classes biject to endpoints (32 at both lengths);
    # cycle has 80 endpoints at n=5 but only 32 endpoints at n=6.
    for length, expected_endpoints in ((5, 80), (6, 32)):
        ctx = si.make_world("cycle")
        t = si.trace_analysis(
            ctx["world"], ctx["initial"], ctx["goal"], length, ctx["non_disrupt"]
        )
        assert t["endpoint_count"] == expected_endpoints


def test_trace_class_probability_weighting_exact():
    ctx = si.make_world("path")
    t5 = si.trace_analysis(
        ctx["world"], ctx["initial"], ctx["goal"], 5, ctx["non_disrupt"]
    )
    # 16 classes have P_UE mass 15/256 and 16 have 1/256; uniform class mass 1/32.
    assert t5["P_UE_class_mass_histogram"] == {"1/256": 16, "15/256": 16}
    assert t5["TV_PUE_vs_uniform_classes"] == "7/16"
    assert t5["TV_uniform_words_vs_PUE_classes"] == "11/80"
    assert t5["TV_uniform_words_vs_uniform_classes"] == "3/10"
    t6 = si.trace_analysis(
        ctx["world"], ctx["initial"], ctx["goal"], 6, ctx["non_disrupt"]
    )
    # At n=6 every trace class has P_UE mass 1/32 although within-class I varies.
    assert t6["P_UE_class_mass_histogram"] == {"1/32": 32}
    assert t6["all_classes_vary_I"] is True
    assert t6["TV_PUE_vs_uniform_classes"] == "0"

    ctxc = si.make_world("cycle")
    tc6 = si.trace_analysis(
        ctxc["world"], ctxc["initial"], ctxc["goal"], 6, ctxc["non_disrupt"]
    )
    assert tc6["P_UE_class_mass_histogram"] == {
        "1/128": 56,
        "1/192": 48,
        "1/512": 64,
        "3/256": 16,
    }
    assert tc6["TV_PUE_vs_uniform_classes"] == "43/184"
    assert tc6["TV_uniform_words_vs_PUE_classes"] == "21/208"
    assert tc6["all_classes_vary_I"] is False


def test_word_level_tv_exact():
    ctx = si.make_world("path")
    for length in (5, 6):
        s = si.finite_horizon_policy_stats(
            ctx["world"], ctx["initial"], ctx["goal"], length, ctx["non_disrupt"]
        )
        tv = si.policy_tv_analysis(
            ctx["world"], ctx["initial"], length, ctx["non_disrupt"], s["total_legal_words"]
        )
        assert tv["TV_PUE_vs_PUH"] == "7/20"
        assert tv["TV_PUE_vs_PUS"] == "0"
    ctxc = si.make_world("cycle")
    for length, expected in ((5, "0"), (6, "21/208")):
        s = si.finite_horizon_policy_stats(
            ctxc["world"], ctxc["initial"], ctxc["goal"], length, ctxc["non_disrupt"]
        )
        tv = si.policy_tv_analysis(
            ctxc["world"], ctxc["initial"], length, ctxc["non_disrupt"], s["total_legal_words"]
        )
        assert tv["TV_PUE_vs_PUH"] == expected
        assert tv["TV_PUE_vs_PUS"] == "0"
    # Disruption-enabled fixed-length UE/US and UE/UH selection bias is nontrivial.
    sfull = si.finite_horizon_policy_stats(
        ctx["world"], ctx["initial"], ctx["goal"], 5, ctx["actions"]
    )
    tvfull = si.policy_tv_analysis(
        ctx["world"], ctx["initial"], 5, ctx["actions"], sfull["total_legal_words"]
    )
    assert tvfull["TV_PUE_vs_PUH"] == "8029897/25140871"
    assert tvfull["TV_PUE_vs_PUS"] == "203558102093/980184240000"


def test_terminal_disruption_free_analysis_exact():
    expected = {
        "path": (160, 35, "7/32", "7/32", 64, 6),
        "cycle": (624, 212, "53/156", "11/32", 512, 9),
    }
    for graph, (total, goal_n, p_uh, p_ue, min_prod, bits) in expected.items():
        ctx = si.make_world(graph)
        term = si.terminal_analysis(
            ctx["world"], ctx["initial"], ctx["goal"], ctx["non_disrupt"]
        )
        assert term["terminal_history_count"] == total
        assert term["goal_terminal_count"] == goal_n
        assert term["P_UH_goal"] == p_uh
        assert term["P_UE_goal"] == p_ue
        assert term["P_US_goal"] == p_ue
        assert term["per_word_UE_equals_US"] is True
        assert term["all_histories_same_length"] is True
        assert term["length_histogram"] == {6: total}
        assert term["min_goal_branch_product"] == min_prod
        assert term["min_goal_self_information_exact_int_bits"] == bits


def test_selection_information_sandwich_exact():
    scenarios = []
    for graph in ("path", "cycle"):
        ctx = si.make_world(graph)
        for length in (5, 6):
            scenarios.append(
                si.scenario_rarity_theorem(
                    ctx["world"], ctx["initial"], ctx["goal"], ctx["non_disrupt"], length,
                    f"{graph}_nd_{length}",
                )
            )
        scenarios.append(
            si.scenario_rarity_theorem(
                ctx["world"], ctx["initial"], ctx["goal"], ctx["actions"], 5,
                f"{graph}_full_5",
            )
        )
    expected_p_left = {
        "path_nd_5": ("1/8", 10, 32, "4"),
        "path_nd_6": ("7/32", 35, 64, "14"),
        "path_full_5": ("433/2240000", 10, 35840, "866/125"),
        "cycle_nd_5": ("13/128", 26, 256, "26"),
        "cycle_nd_6": ("11/32", 212, 512, "176"),
        "cycle_full_5": ("13/35000", 26, 70000, "26"),
    }
    seen = set()
    for th in scenarios:
        label = th["label"]
        seen.add(label)
        p, ng, prod, left = expected_p_left[label]
        assert th["p_UE_goal"] == p
        assert th["goal_history_count"] == ng
        assert th["min_goal_branch_product"] == prod
        assert th["exact_lower_product_times_p"] == left
        assert th["lower_bound_holds_exact"] is True
        assert th["upper_bound_holds_exact"] is True
        assert F(th["exact_lower_product_times_p"]) >= 1
        assert F(th["exact_lower_product_times_p"]) <= ng
    assert seen == set(expected_p_left)
    # Equality cases are exact and meaningful.
    by = {th["label"]: th for th in scenarios}
    assert by["cycle_nd_5"]["upper_bound_equality_exact"] is True
    assert by["cycle_full_5"]["upper_bound_equality_exact"] is True
    assert by["path_nd_6"]["upper_bound_equality_exact"] is False


def test_every_goal_word_satisfies_deterministic_lower_bound():
    ctx = si.make_world("path")
    recs = si.enumerate_enabled_words(ctx["world"], ctx["initial"], 6, ctx["non_disrupt"])
    goal_recs = [(w, st) for w, st in recs if ctx["goal"](st)]
    p = sum(
        Fraction(1, si.branch_data(ctx["world"], ctx["initial"], w, ctx["non_disrupt"])["product"])
        for w, _st in goal_recs
    )
    for w, _st in goal_recs:
        prod = si.branch_data(ctx["world"], ctx["initial"], w, ctx["non_disrupt"])["product"]
        assert prod * p >= 1


def test_intervention_game_exact():
    for graph in ("path", "cycle"):
        ctx = si.make_world(graph)
        g5 = si.intervention_game(
            ctx["world"], ctx["initial"], ctx["goal"], ctx["non_disrupt"], 5
        )
        g6 = si.intervention_game(
            ctx["world"], ctx["initial"], ctx["goal"], ctx["non_disrupt"], 6
        )
        f5 = si.intervention_game(ctx["world"], ctx["initial"], ctx["goal"], ctx["actions"], 5)
        f6 = si.intervention_game(ctx["world"], ctx["initial"], ctx["goal"], ctx["actions"], 6)
        assert g5["min_interventions"] == 3 and g5["min_minus_one_fails"] is True
        assert g6["min_interventions"] == 3 and g6["min_minus_one_fails"] is True
        assert f5["min_interventions"] == 5 and f5["min_minus_one_fails"] is True
        assert f6["min_interventions"] == 5 and f6["min_minus_one_fails"] is True
        assert f5["threshold_info"]["intervention_options_at_k"] == ["nucleate_1"]
        assert g5["threshold_info"]["environment_universal_win_at_k"] is True


def test_fairness_scc_classification_exact(results):
    expected = {
        "path": (983, 25, [706, 1], [1], 160, 35, 125),
        "cycle": (1217, 44, [690, 1], [1], 624, 212, 412),
    }
    for graph, (states, goals, strong_sizes, gouda_sizes, nd_tot, nd_g, nd_ng) in expected.items():
        f = results["graphs"][graph]["fairness"]
        assert f["full_actions_reachable_states"] == states
        assert f["full_actions_goal_states_in_reachable"] == goals
        assert f["event_strong_fair_avoiding_scc_sizes"] == strong_sizes
        assert f["event_weak_fair_avoiding_scc_sizes"] == strong_sizes
        assert f["gouda_transition_fair_avoiding_scc_sizes"] == gouda_sizes
        assert f["disruption_free_terminal_histories"] == nd_tot
        assert f["disruption_free_terminal_goal_histories"] == nd_g
        assert f["disruption_free_terminal_non_goal_histories"] == nd_ng
        trivial = f["trivial_all_vac_fair_lasso"]
        assert trivial["prefix_actions"] == ["disrupt_0", "disrupt_2"]
        assert trivial["loop_actions"] == [f"disrupt_{i}" for i in range(6)]
        assert trivial["all_prefix_and_loop_states_non_goal"] is True
        assert trivial["gouda_transition_fair"] is True


def test_nontrivial_fair_lasso_replays_exactly(results, walks):
    for graph in ("path", "cycle"):
        ctx = si.make_world(graph)
        w = ctx["world"]
        goal = ctx["goal"]
        actions = ctx["actions"]
        state = ctx["initial"]
        entry = results["graphs"][graph]["fairness"]["nontrivial_event_strong_fair_lasso"]
        walk_file = walks["graphs"][graph]["nontrivial_event_strong_fair_walk"]
        walk = walk_file["walk"]
        # prefix reaches the SCC root while avoiding the goal
        for a in walk_file["prefix_actions"]:
            nxt = si.apply_event(w, state, a)
            assert nxt is not None and not goal(nxt)
            state = nxt
        assert list(state) == entry["root_state"]
        visited = set()
        fired = set()
        for step in walk:
            u = tuple(step["from"])
            v = tuple(step["to"])
            a = step["event"]
            assert u == state
            nxt = si.apply_event(w, u, a)
            assert nxt == v and not goal(nxt)
            visited.add(u)
            fired.add(a)
            state = v
        assert list(state) == entry["root_state"]
        assert len(walk) == entry["verification"]["walk_length"]
        assert len(fired) == 24
        assert entry["verification"]["all_enabled_events_at_visited_fired"] is True
        enabled_at_visited = {a for st in visited for a in si.enabled_actions(w, st, actions)}
        assert enabled_at_visited <= fired
        assert entry["verification"]["exact_replay_closes_and_avoids_goal"] is True
        assert entry["prefix_avoids_goal"] is True


def test_selection_bias_likelihood_ratios(results):
    cycle = results["graphs"]["cycle"]
    assert cycle["fixed_length_non_disrupt"]["6"]["selection_bias"][
        "likelihood_ratio_P_UE_over_P_UH"
    ] == "429/424"
    assert cycle["fixed_length_non_disrupt"]["6"]["selection_bias"][
        "likelihood_ratio_P_UE_over_P_UC"
    ] == "253/252"
    path_full5 = results["graphs"]["path"]["fixed_length_full_actions"]["5"]["selection_bias"]
    assert path_full5["likelihood_ratio_P_UE_over_P_UH"] == "4533943/11200000"
    assert path_full5["likelihood_ratio_P_UE_over_P_US"] == "8522739/350000"
    cycle_full5 = results["graphs"]["cycle"]["fixed_length_full_actions"]["5"]["selection_bias"]
    assert cycle_full5["likelihood_ratio_P_UE_over_P_UH"] == "41/125"
    assert cycle_full5["likelihood_ratio_P_UE_over_P_US"] == "78732/4375"


def test_results_json_exact_field_hygiene(results):
    """Only explicitly named approximate log fields may contain floats."""
    bad = []

    def walk(obj, path=()):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, float) and "approx" not in k:
                    bad.append(("/".join(path + (k,)), v))
                walk(v, path + (k,))
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, path + (str(i),))

    walk(results)
    assert bad == []


def test_no_silent_goal_change_within_non_disrupt_process():
    # Once a goal is reached in the disruption-free monotone world, it persists.
    for graph in ("path", "cycle"):
        ctx = si.make_world(graph)
        for length in (5, 6):
            recs = si.enumerate_enabled_words(
                ctx["world"], ctx["initial"], length, ctx["non_disrupt"]
            )
            for w, st in recs:
                if ctx["goal"](st):
                    # any enabled non-disrupt extension leaves goal true
                    for a in si.enabled_actions(ctx["world"], st, ctx["non_disrupt"]):
                        nxt = si.apply_event(ctx["world"], st, a)
                        assert ctx["goal"](nxt) is True
