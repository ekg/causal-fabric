#!/usr/bin/env python3
"""E6 study: resource-constrained endogenous scheduling and selection attribution.

Builds all small finite worlds, computes exact laws and exact KL certificates,
checks the stated bounds/counterexamples, and writes ``data/e6_results.json``.
Standard library only; all probabilities are exact Fractions.  No floats are
load-bearing; only fields ending in ``_bits_approx`` are display floats.
"""
from __future__ import annotations

from fractions import Fraction
import json
import os
import sys
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple

from e6_core import (
    EventSpec,
    LocalWorld,
    bernoulli_kl_logarg,
    conditional_law,
    doob_h,
    doob_kernel,
    fixed_histories,
    fstr,
    goal_law,
    histories,
    kl_approx_bits,
    kl_cmp_log2,
    kl_equal_log2,
    kl_logarg,
    law_dicts,
    law_from_records,
    log2_approx,
    make_w_charge,
    make_w_depth,
    make_w_flag,
    make_w_flag_build,
    make_w_ladder,
    make_w_raw,
    make_w_reuse,
    make_w_site,
    make_w_tri,
    policy_goal_law,
    policy_histories,
    policy_law,
    records_with_uniform,
    state_kernel,
    terminal_histories,
    uniform_ue_kernel,
    uniform_us_kernel,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def prepare(world: LocalWorld, length: int | None) -> Tuple[List[Dict[str, Any]], Dict[str, Dict[Tuple[str, ...], Fraction]], Dict[Tuple[str, ...], bool]]:
    recs = records_with_uniform(histories(world, length), world)
    laws = law_dicts(recs)
    goal_map = {r["word"]: r["goal"] for r in recs}
    return recs, laws, goal_map


def tv_distance(P: Mapping[Tuple[str, ...], Fraction], Q: Mapping[Tuple[str, ...], Fraction]) -> Fraction:
    keys = set(P) | set(Q)
    total = Fraction(0)
    for w in keys:
        total += abs(Fraction(P.get(w, 0)) - Fraction(Q.get(w, 0)))
    return total / 2


def prefix_action_dist(
    records: Sequence[Dict[str, Any]], prefix: Tuple[str, ...], key: str
) -> Dict[str, Fraction]:
    matched = [r for r in records if r["word"][: len(prefix)] == prefix and len(r["word"]) > len(prefix)]
    total = sum((Fraction(r[key]) for r in matched), Fraction(0))
    if total <= 0:
        raise ValueError("no records match prefix")
    out: Dict[str, Fraction] = {}
    for r in matched:
        a = r["word"][len(prefix)]
        out[a] = out.get(a, Fraction(0)) + Fraction(r[key])
    return {a: p / total for a, p in sorted(out.items())}


def reachable_states(world: LocalWorld, cap: int = 100000) -> List[Tuple[Any, ...]]:
    seen = {world.initial}
    stack = [world.initial]
    out = []
    while stack:
        s = stack.pop()
        out.append(s)
        if len(out) > cap:
            raise RuntimeError("state cap exceeded")
        if world.is_terminal(s):
            continue
        for a in world.enabled(s):
            nxt = world.apply(s, a)
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return out


def max_enabled_count(world: LocalWorld) -> int:
    return max(len(world.enabled(s)) for s in reachable_states(world))


def deterministic_state_policy(world: LocalWorld, state_choice: Mapping[Tuple[Any, ...], str]) -> Any:
    def table(state: Tuple[Any, ...]) -> Dict[str, Fraction]:
        en = world.enabled(state)
        if state in state_choice:
            chosen = state_choice[state]
            if chosen not in en:
                raise AssertionError("state choice is disabled")
            return {chosen: Fraction(1)}
        if not en:
            raise AssertionError("nonterminal state with no enabled action")
        return {en[0]: Fraction(1)}

    return state_kernel(table)


def assert_true(condition: bool, label: str) -> None:
    if not condition:
        raise AssertionError(f"check failed: {label}")


# ---------------------------------------------------------------------------
# Section 1: uniform baselines UE, US, UH
# ---------------------------------------------------------------------------

def baseline_section() -> Dict[str, Any]:
    # --- W_tri ---------------------------------------------------------
    w = make_w_tri()
    recs, laws, goal_map = prepare(w, 2)
    q = {k: goal_law(laws[k], goal_map) for k in ("P_UE", "P_US", "P_UH")}
    assert_true(q["P_UE"] == Fraction(2, 3), "W_tri q_UE")
    assert_true(q["P_US"] == Fraction(5, 8), "W_tri q_US")
    assert_true(q["P_UH"] == Fraction(3, 5), "W_tri q_UH")
    assert_true(len(recs) == 5, "W_tri five words")
    goal_words = sorted([r["word"] for r in recs if r["goal"]])

    forcing: Dict[str, Any] = {}
    for key in ("P_UE", "P_US", "P_UH"):
        cond = conditional_law(laws[key], goal_map)
        target = Fraction(1, q[key])
        eq = kl_equal_log2(cond, laws[key], target)
        assert_true(eq, f"W_tri conditional KL equality {key}")
        forcing[key] = {
            "q": fstr(q[key]),
            "forcing_KL_is_log2_inv_q": fstr(target),
            "conditional_KL_equals_bound": eq,
            "conditional_KL_bits_approx": kl_approx_bits(cond, laws[key]),
        }

    # deterministic state-feedback plan choosing word a a'
    kernel_plan = deterministic_state_policy(
        w, {(0, 0, 0): "a", (1, 0, 0): "a'"}
    )
    pgoal, plan_law = policy_goal_law(w, kernel_plan, length=2)
    assert_true(pgoal == 1, "W_tri plan goal")
    assert_true(set(plan_law) == {("a", "a'")}, "W_tri plan is single word")
    plan_costs = {}
    for key in ("P_UE", "P_US", "P_UH"):
        word_p = laws[key][("a", "a'")]
        target = Fraction(1, word_p)
        assert_true(kl_equal_log2(plan_law, laws[key], target), f"W_tri plan cost {key}")
        plan_costs[key] = {
            "word_probability": fstr(word_p),
            "KL_is_log2": fstr(target),
            "KL_bits_approx": log2_approx(target),
        }
    assert_true(plan_costs["P_UE"]["KL_is_log2"] == "3", "plan UE 3")
    assert_true(plan_costs["P_US"]["KL_is_log2"] == "4", "plan US 4")
    assert_true(plan_costs["P_UH"]["KL_is_log2"] == "5", "plan UH 5")

    # UE plan sandwich values
    goal_products = sorted(r["product"] for r in recs if r["goal"])
    b_min = min(goal_products)
    N_G = len(goal_words)
    N_eff = q["P_UE"] * b_min
    assert_true(b_min == 3 and N_G == 3, "W_tri plan sandwich inputs")
    assert_true(N_eff == 2, "W_tri N_eff")
    assert_true(Fraction(1) <= N_eff <= Fraction(N_G), "W_tri sandwich")

    # check UE and US are consistent state-feedback kernels
    ue_law = policy_law(w, uniform_ue_kernel(w), length=2)
    us_law = policy_law(w, uniform_us_kernel(w), length=2)
    assert_true(ue_law == laws["P_UE"], "W_tri UE kernel")
    assert_true(us_law == laws["P_US"], "W_tri US kernel")

    w_tri = {
        "description": w.description,
        "n_sites": w.n_sites,
        "actions": list(w.actions()),
        "fixed_length": 2,
        "legal_word_count": len(recs),
        "goal_word_count": N_G,
        "goal_words": [list(x) for x in goal_words],
        "word_weights": {
            " ".join(r["word"]): {
                "P_UE": fstr(r["P_UE"]),
                "P_US": fstr(r["P_US"]),
                "P_UH": fstr(r["P_UH"]),
                "goal": r["goal"],
            }
            for r in recs
        },
        "q": {k: fstr(q[k]) for k in q},
        "TV": {
            "P_UE_vs_P_UH": fstr(tv_distance(laws["P_UE"], laws["P_UH"])),
            "P_US_vs_P_UH": fstr(tv_distance(laws["P_US"], laws["P_UH"])),
            "P_UE_vs_P_US": fstr(tv_distance(laws["P_UE"], laws["P_US"])),
        },
        "forcing_conditional": forcing,
        "deterministic_state_feedback_plan_a_a_prime": plan_costs,
        "UE_plan_sandwich": {
            "goal_products": goal_products,
            "b_min": b_min,
            "N_G": N_G,
            "N_eff": fstr(N_eff),
            "I_sel_is_log2": fstr(Fraction(1, q["P_UE"])),
            "c_is_log2": str(b_min),
            "sandwich_holds": bool(Fraction(1) <= N_eff <= Fraction(N_G)),
        },
        "P_UE_is_state_feedback": ue_law == laws["P_UE"],
        "P_US_is_state_feedback": us_law == laws["P_US"],
        "q_order": "P_US < P_UE < P_UH",
    }
    assert_true(tv_distance(laws["P_UE"], laws["P_UH"]) == Fraction(2, 15), "tri TV UE UH")
    assert_true(tv_distance(laws["P_US"], laws["P_UH"]) == Fraction(3, 20), "tri TV US UH")
    assert_true(tv_distance(laws["P_UE"], laws["P_US"]) == Fraction(1, 6), "tri TV UE US")

    # --- W_site --------------------------------------------------------
    ws = make_w_site()
    recs_s, laws_s, goal_map_s = prepare(ws, 2)
    q_s = {k: goal_law(laws_s[k], goal_map_s) for k in ("P_UE", "P_US", "P_UH")}
    assert_true(q_s["P_UE"] == Fraction(1, 3), "W_site q_UE")
    assert_true(q_s["P_US"] == Fraction(1, 2), "W_site q_US")
    assert_true(q_s["P_UH"] == Fraction(1, 3), "W_site q_UH")
    assert_true(laws_s["P_UE"] == laws_s["P_UH"], "W_site UE=UH")
    tv_s = tv_distance(laws_s["P_US"], laws_s["P_UE"])
    assert_true(tv_s == Fraction(7, 36), "W_site TV")
    forcing_s = {}
    for key in ("P_UE", "P_US", "P_UH"):
        cond = conditional_law(laws_s[key], goal_map_s)
        target = Fraction(1, q_s[key])
        eq = kl_equal_log2(cond, laws_s[key], target)
        assert_true(eq, f"W_site KL equality {key}")
        forcing_s[key] = {
            "q": fstr(q_s[key]),
            "forcing_KL_is_log2_inv_q": fstr(target),
            "conditional_KL_equals_bound": eq,
        }

    w_site = {
        "description": ws.description,
        "n_sites": ws.n_sites,
        "actions": list(ws.actions()),
        "fixed_length": 2,
        "legal_word_count": len(recs_s),
        "goal_word_count": sum(1 for r in recs_s if r["goal"]),
        "q": {k: fstr(q_s[k]) for k in q_s},
        "TV_P_US_vs_P_UE": fstr(tv_s),
        "P_UE_equals_P_UH_per_word": laws_s["P_UE"] == laws_s["P_UH"],
        "forcing_conditional": forcing_s,
        "q_order": "P_UE = P_UH < P_US (opposite of W_tri)",
    }

    assert_true(q["P_US"] < q["P_UE"] and q_s["P_US"] > q_s["P_UE"], "US order flips")
    return {
        "W_tri": w_tri,
        "W_site": w_site,
        "ordering_counterexample": {
            "W_tri": "q_US=5/8 < q_UE=2/3",
            "W_site": "q_US=1/2 > q_UE=1/3",
            "no_universal_site_vs_event_ordering": True,
        },
    }


# ---------------------------------------------------------------------------
# Section 2: external history vs internal structure-dependent schedulers
# ---------------------------------------------------------------------------

def external_internal_section() -> Dict[str, Any]:
    # --- W_raw ---------------------------------------------------------
    wr = make_w_raw()
    recs_r, laws_r, goal_map_r = prepare(wr, 2)
    q_r = goal_law(laws_r["P_UE"], goal_map_r)
    assert_true(q_r == Fraction(3, 4), "W_raw q")
    assert_true(len(recs_r) == 4, "W_raw words")
    for key in ("P_UE", "P_US", "P_UH"):
        assert_true(sum(laws_r[key].values(), Fraction(0)) == 1, "W_raw normalized")
    assert_true(
        all(laws_r["P_UE"][w] == Fraction(1, 4) for w in laws_r["P_UE"]), "W_raw uniform"
    )

    # external history-dependent conditional policy P_UE(.|goal)
    def external_kernel(state: Tuple[Any, ...], word: Tuple[str, ...]) -> Dict[str, Fraction]:
        if word == ():
            return {"a": Fraction(2, 3), "b": Fraction(1, 3)}
        if word == ("a",):
            return {"a": Fraction(1, 2), "b": Fraction(1, 2)}
        if word == ("b",):
            return {"a": Fraction(1), "b": Fraction(0)}
        raise AssertionError("external kernel called beyond horizon")

    pgoal_ext, law_ext = policy_goal_law(wr, external_kernel, length=2)
    assert_true(pgoal_ext == 1, "W_raw external goal 1")
    assert_true(kl_equal_log2(law_ext, laws_r["P_UE"], Fraction(4, 3)), "W_raw external KL log2 4/3")
    assert_true(kl_equal_log2(law_ext, laws_r["P_UE"], Fraction(1, q_r)), "W_raw external attains bound")

    # state feedback on W_raw: one state; r=1 required to force
    def consistent_kernel(r: Fraction) -> Any:
        return state_kernel(lambda state: {"a": r, "b": 1 - r})

    p_r1, law_r1 = policy_goal_law(wr, consistent_kernel(Fraction(1)), length=2)
    assert_true(p_r1 == 1, "W_raw consistent r=1 goal")
    assert_true(kl_equal_log2(law_r1, laws_r["P_UE"], Fraction(4)), "W_raw consistent cost log2 4")
    grid_goals = {}
    for r in [Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(2, 3), Fraction(3, 4)]:
        pg, _ = policy_goal_law(wr, consistent_kernel(r), length=2)
        grid_goals[fstr(r)] = fstr(pg)
        assert_true(pg < 1, "W_raw r<1 leaves bb positive")
    assert_true(Fraction(1) - (Fraction(1) - Fraction(3, 4)) ** 2 == Fraction(15, 16), "W_raw formula sanity")

    # time-indexed open-loop policy r1=1, r2=1/2
    def time_indexed_kernel(r1: Fraction, r2: Fraction) -> Any:
        def kernel(state: Tuple[Any, ...], word: Tuple[str, ...]) -> Dict[str, Fraction]:
            r = r1 if len(word) == 0 else r2
            return {"a": r, "b": 1 - r}

        return kernel

    p_ti, law_ti = policy_goal_law(wr, time_indexed_kernel(Fraction(1), Fraction(1, 2)), length=2)
    assert_true(p_ti == 1, "W_raw time-indexed goal")
    assert_true(kl_equal_log2(law_ti, laws_r["P_UE"], Fraction(2)), "W_raw time-indexed cost log2 2")
    grid_ti = {}
    for r1, r2 in [
        (Fraction(1), Fraction(1, 4)),
        (Fraction(1), Fraction(1, 2)),
        (Fraction(1, 2), Fraction(1)),
        (Fraction(2, 3), Fraction(1)),
    ]:
        pg, _ = policy_goal_law(wr, time_indexed_kernel(r1, r2), length=2)
        grid_ti[f"{fstr(r1)},{fstr(r2)}"] = fstr(pg)
        assert_true(pg == 1, "time-indexed grid forcing")

    # --- W_flag --------------------------------------------------------
    wf = make_w_flag()
    recs_f, laws_f, goal_map_f = prepare(wf, 2)
    q_f = goal_law(laws_f["P_UE"], goal_map_f)
    assert_true(q_f == Fraction(3, 4), "W_flag q")
    assert_true(len(recs_f) == 4, "W_flag words")
    for key in ("P_UE", "P_US", "P_UH"):
        assert_true(all(laws_f[key][w] == Fraction(1, 4) for w in laws_f[key]), "W_flag uniform")

    doob_f = doob_kernel(wf)
    pgoal_f, law_f = policy_goal_law(wf, doob_f, length=2)
    assert_true(pgoal_f == 1, "W_flag Doob goal 1")
    assert_true(kl_equal_log2(law_f, laws_f["P_UE"], Fraction(4, 3)), "W_flag Doob KL log2 4/3")
    assert_true(kl_equal_log2(law_f, laws_f["P_UE"], Fraction(1, q_f)), "W_flag Doob attains bound")

    # label isomorphism between W_raw and W_flag word laws
    iso = {
        ("a", "a"): ("a1", "a2"),
        ("a", "b"): ("a1", "b2"),
        ("b", "a"): ("b1", "rescue"),
        ("b", "b"): ("b1", "fail"),
    }
    same_iso = all(
        laws_r["P_UE"][k] == laws_f["P_UE"][v] and goal_map_r[k] == goal_map_f[v]
        for k, v in iso.items()
    )
    assert_true(same_iso, "W_raw/W_flag same uniform word law up to iso")

    # --- W_depth -------------------------------------------------------
    wd = make_w_depth()
    recs_d, laws_d, goal_map_d = prepare(wd, 2)
    q_d = {k: goal_law(laws_d[k], goal_map_d) for k in ("P_UE", "P_US", "P_UH")}
    assert_true(q_d["P_UE"] == Fraction(3, 4), "W_depth q_UE")
    assert_true(q_d["P_US"] == Fraction(3, 4), "W_depth q_US")
    assert_true(q_d["P_UH"] == Fraction(2, 3), "W_depth q_UH")
    dist_ue_0 = prefix_action_dist(recs_d, (), "P_UE")
    dist_ue_a = prefix_action_dist(recs_d, ("a",), "P_UE")
    dist_uh_0 = prefix_action_dist(recs_d, (), "P_UH")
    dist_uh_a = prefix_action_dist(recs_d, ("a",), "P_UH")
    assert_true(dist_ue_0 == {"a": Fraction(1, 2), "b": Fraction(1, 2)}, "depth UE d0")
    assert_true(dist_ue_a == {"a": Fraction(1, 2), "b": Fraction(1, 2)}, "depth UE d1")
    assert_true(dist_uh_0 == {"a": Fraction(2, 3), "b": Fraction(1, 3)}, "depth UH d0")
    assert_true(dist_uh_a == {"a": Fraction(1, 2), "b": Fraction(1, 2)}, "depth UH d1")
    prefix_states_0 = recs_d[0]["prefix_states"][0]
    state_after_a = next(r["prefix_states"][1] for r in recs_d if r["word"][0] == "a")
    assert_true(prefix_states_0 == state_after_a, "W_depth state0 revisited")

    # --- W_flag_build --------------------------------------------------
    wfb = make_w_flag_build()
    recs_fb, laws_fb, goal_map_fb = prepare(wfb, 3)
    q_fb = goal_law(laws_fb["P_UE"], goal_map_fb)
    assert_true(q_fb == Fraction(3, 4), "W_flag_build q")
    doob_fb = doob_kernel(wfb)
    pgoal_fb, law_fb = policy_goal_law(wfb, doob_fb, length=3)
    assert_true(pgoal_fb == 1, "W_flag_build Doob goal")
    assert_true(kl_equal_log2(law_fb, laws_fb["P_UE"], Fraction(4, 3)), "W_flag_build Doob KL")
    # every goal history contains exactly one forced mark event, path length 3
    goal_words_fb = [r["word"] for r in recs_fb if r["goal"]]
    assert_true(all(len(w) == 3 and w[0] == "mark" for w in goal_words_fb), "flagbuild paths")
    build_events = sum(1 for w in goal_words_fb for a in w if a == "mark")
    assert_true(build_events == 3, "flagbuild 3*1 mark")  # 3 goal words, one mark each

    raw_out = {
        "description": wr.description,
        "n_sites": wr.n_sites,
        "actions": list(wr.actions()),
        "fixed_length": 2,
        "word_weights": {
            " ".join(r["word"]): {
                "P_UE": fstr(r["P_UE"]), "P_US": fstr(r["P_US"]), "P_UH": fstr(r["P_UH"]),
                "goal": r["goal"],
            }
            for r in recs_r
        },
        "q": fstr(q_r),
        "lower_bound_KL_is_log2": fstr(Fraction(1, q_r)),
        "external_history_conditional": {
            "goal_probability": fstr(pgoal_ext),
            "KL_is_log2": "4/3",
            "attains_lower_bound": kl_equal_log2(law_ext, laws_r["P_UE"], Fraction(1, q_r)),
            "conditional_after_a": {"a": "1/2", "b": "1/2"},
            "conditional_after_b": {"a": "1", "b": "0"},
            "state_feedback_implementable": False,
            "why": "same state 0 after prefixes a and b but different kernels",
        },
        "consistent_state_feedback": {
            "min_forcing_KL_is_log2": "4",
            "min_forcing_KL_bits_approx": 2.0,
            "requires_r_equals_1": True,
            "grid_goal_probabilities": grid_goals,
            "state_feedback_implementable": True,
        },
        "time_indexed_open_loop": {
            "min_forcing_KL_is_log2": "2",
            "min_forcing_KL_bits_approx": 1.0,
            "witness_r1_r2": ["1", "1/2"],
            "witness_KL_is_log2": "2",
            "grid_goal_probabilities": grid_ti,
            "state_feedback_implementable": False,
            "why": "depends on step index, not on current state",
        },
    }

    flag_out = {
        "description": wf.description,
        "n_sites": wf.n_sites,
        "actions": list(wf.actions()),
        "fixed_length": 2,
        "word_weights": {
            " ".join(r["word"]): {
                "P_UE": fstr(r["P_UE"]), "P_US": fstr(r["P_US"]), "P_UH": fstr(r["P_UH"]),
                "goal": r["goal"],
            }
            for r in recs_f
        },
        "q": fstr(q_f),
        "same_uniform_word_law_as_W_raw_up_to_label_iso": same_iso,
        "state_feedback_doob": {
            "goal_probability": fstr(pgoal_f),
            "KL_is_log2": "4/3",
            "attains_lower_bound": kl_equal_log2(law_f, laws_f["P_UE"], Fraction(1, q_f)),
            "state_feedback_implementable": True,
        },
        "internal_memory_advantage_over_W_raw_consistent_is_log2": "3",
        "distinguishing_states_after_first_event": {"a": 1, "b": 2},
    }

    depth_out = {
        "description": wd.description,
        "n_sites": wd.n_sites,
        "actions": list(wd.actions()),
        "fixed_length": 2,
        "q": {k: fstr(q_d[k]) for k in q_d},
        "word_weights": {
            " ".join(r["word"]): {
                "P_UE": fstr(r["P_UE"]), "P_US": fstr(r["P_US"]), "P_UH": fstr(r["P_UH"]),
                "goal": r["goal"],
            }
            for r in recs_d
        },
        "state0_conditional": {
            "P_UE_depth0": {k: fstr(v) for k, v in dist_ue_0.items()},
            "P_UE_depth1_after_a": {k: fstr(v) for k, v in dist_ue_a.items()},
            "P_UH_depth0": {k: fstr(v) for k, v in dist_uh_0.items()},
            "P_UH_depth1_after_a": {k: fstr(v) for k, v in dist_uh_a.items()},
        },
        "state0_revisited_at_depth0_and_depth1": bool(prefix_states_0 == state_after_a),
        "P_UH_is_consistent_state_feedback": False,
        "why": "state 0 requires kernel (2/3,1/3) at depth 0 and (1/2,1/2) at depth 1",
    }

    flagbuild_out = {
        "description": wfb.description,
        "n_sites": wfb.n_sites,
        "actions": list(wfb.actions()),
        "fixed_length": 3,
        "q": fstr(q_fb),
        "word_weights": {
            " ".join(r["word"]): {"P_UE": fstr(r["P_UE"]), "P_US": fstr(r["P_US"]), "P_UH": fstr(r["P_UH"]), "goal": r["goal"]}
            for r in recs_fb
        },
        "state_feedback_doob_KL_is_log2": "4/3",
        "goal_path_event_count": 3,
        "forced_build_events_per_goal_history": 1,
        "KL_same_as_W_flag": True,
    }

    return {
        "W_raw": raw_out,
        "W_flag": flag_out,
        "W_depth": depth_out,
        "W_flag_build": flagbuild_out,
        "ladder_summary": {
            "external_egress_KL_is_log2": ["4/3", "2", "4"],
            "interpretation": "log2(4/3) < 1 bit (time-indexed) < 2 bits (consistent state feedback)",
        },
    }


# ---------------------------------------------------------------------------
# Section 3: control tokens and rule-relative build events
# ---------------------------------------------------------------------------

def control_token_section() -> Dict[str, Any]:
    ladders = {}
    for L, k in [(4, 2), (3, 3)]:
        w = make_w_ladder(L, k)
        recs, laws, goal_map = prepare(w, None)
        q = goal_law(laws["P_UE"], goal_map)
        assert_true(q == Fraction(1, k ** L), f"ladder q L{L} k{k}")
        goal_words = [r["word"] for r in recs if r["goal"]]
        assert_true(len(goal_words) == 1, "unique goal word")
        cond = conditional_law(laws["P_UE"], goal_map)
        assert_true(kl_equal_log2(cond, laws["P_UE"], Fraction(k ** L)), "ladder conditional KL")
        M = max_enabled_count(w)
        assert_true(M == k, "ladder M")
        controlled_steps = L
        assert_true(controlled_steps * (k ** 0) == L, "controlled steps")
        ladders[f"W_ladder_L{L}_k{k}"] = {
            "description": w.description,
            "L": L,
            "k": k,
            "terminal_history_count": len(recs),
            "goal_word_count": len(goal_words),
            "q": fstr(q),
            "M_max_enabled_count": M,
            "forcing_KL_is_log2": fstr(k ** L),
            "forcing_KL_bits_approx": log2_approx(Fraction(k ** L)),
            "controlled_steps": controlled_steps,
            "lower_bound_C_times_log2_M": "L*log2(k) = log2(1/q)",
            "token_bound_tight": True,
        }

    # charge prefix worlds
    charge_out = {}
    for mode in ("inc", "set"):
        w = make_w_charge(4, 2, mode)
        recs, laws, goal_map = prepare(w, None)
        q = goal_law(laws["P_UE"], goal_map)
        assert_true(q == Fraction(1, 16), f"charge {mode} q")
        goal_words = [r["word"] for r in recs if r["goal"]]
        assert_true(len(goal_words) == 1, f"charge {mode} unique goal")
        gw = goal_words[0]
        charge_events = sum(1 for a in gw if a == "charge")
        cond = conditional_law(laws["P_UE"], goal_map)
        assert_true(kl_equal_log2(cond, laws["P_UE"], Fraction(16)), f"charge {mode} KL")
        charge_out[mode] = {
            "description": w.description,
            "charge_rule": "t:=t+1" if mode == "inc" else "t:=L (one event)",
            "q": fstr(q),
            "forcing_KL_is_log2": "16",
            "forcing_KL_bits_approx": 4.0,
            "controlled_steps_required": 4,
            "charge_events_in_goal_history": charge_events,
            "goal_history_length": len(gw),
            "goal_word": list(gw),
        }
    assert_true(
        charge_out["inc"]["charge_events_in_goal_history"] == 4
        and charge_out["set"]["charge_events_in_goal_history"] == 1,
        "charge build events differ",
    )
    assert_true(
        charge_out["inc"]["forcing_KL_is_log2"] == charge_out["set"]["forcing_KL_is_log2"],
        "charge KL identical",
    )
    return {
        "ladders": ladders,
        "W_charge_L4_k2": {
            "inc": charge_out["inc"],
            "set": charge_out["set"],
            "same_state_alphabet_and_same_KL": True,
            "build_event_count_representation_relative": True,
            "counterexample": "one event setting t:=L supplies the same 4 controlled steps as four +1 charge events; selection KL is unchanged",
        },
    }


# ---------------------------------------------------------------------------
# Section 4: reusable structure credit and attribution
# ---------------------------------------------------------------------------

def structure_reuse_section() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for r in range(1, 6):
        w = make_w_reuse(r)
        recs, laws, goal_map = prepare(w, None)
        q_ue = goal_law(laws["P_UE"], goal_map)
        q_us = goal_law(laws["P_US"], goal_map)
        q_uh = goal_law(laws["P_UH"], goal_map)
        assert_true(q_ue == Fraction(1, 2) + Fraction(1, 2 ** (r + 1)), f"reuse q_UE r{r}")
        assert_true(q_us == q_ue, f"reuse q_US=q_UE r{r}")
        assert_true(q_uh == Fraction(2, r + 2), f"reuse q_UH r{r}")

        doob = doob_kernel(w)
        pgoal, law_doob = policy_goal_law(w, doob)
        assert_true(pgoal == 1, f"reuse Doob goal r{r}")
        assert_true(kl_equal_log2(law_doob, laws["P_UE"], Fraction(1, q_ue)), f"reuse Doob KL r{r}")

        # deterministic build policy: always build at R, then follow uniform/forced
        def build_kernel(state: Tuple[Any, ...], word: Tuple[str, ...]) -> Dict[str, Fraction]:
            if state == (0, 0):
                return {"build": Fraction(1)}
            en = w.enabled(state)
            return {a: Fraction(1, len(en)) for a in en}

        pgoal_b, law_b = policy_goal_law(w, build_kernel)
        assert_true(pgoal_b == 1, f"reuse build goal r{r}")
        assert_true(kl_equal_log2(law_b, laws["P_UE"], Fraction(2)), f"reuse build KL log2 2 r{r}")

        # structure credit at S = (1,0) vs unstructured kappa(S) = (0,1)
        q_kappa = doob_h(w, (0, 1))
        assert_true(q_kappa == Fraction(1, 2 ** r), f"reuse q kappa(S) r{r}")
        credit_prob = Fraction(1, q_kappa)   # q(S)=1
        credit_plan = Fraction(2 ** r)       # branch product from (0,1)
        build_cost = Fraction(2)             # branch product of build at R
        assert_true(credit_prob == Fraction(2 ** r), f"reuse credit prob r{r}")
        assert_true(credit_prob / build_cost == Fraction(2 ** (r - 1)), f"reuse net credit r{r}")

        out[str(r)] = {
            "r": r,
            "terminal_history_count": len(recs),
            "goal_word_count": sum(1 for x in recs if x["goal"]),
            "q_UE": fstr(q_ue),
            "q_US": fstr(q_us),
            "q_UH": fstr(q_uh),
            "doob_state_feedback_KL_is_log2_inv_q": fstr(Fraction(1, q_ue)),
            "doob_attains_lower_bound": kl_equal_log2(law_doob, laws["P_UE"], Fraction(1, q_ue)),
            "deterministic_build_KL_is_log2": "2",
            "q_kappa_S": fstr(q_kappa),
            "credit_prob_is_log2": fstr(credit_prob),
            "credit_plan_is_log2": fstr(credit_plan),
            "build_cost_is_log2": fstr(build_cost),
            "net_credit_is_log2": fstr(credit_prob / build_cost),
            "net_credit_bits_approx": log2_approx(credit_prob / build_cost),
        }
    assert_true(out["5"]["net_credit_is_log2"] == "16", "r=5 net 16 = log2 16 =4 bits")
    return {
        "worlds": out,
        "counterexample": "one build event (cost <=1 bit) yields r bits of structural credit and r-1 net bits; per-build-event credit is unbounded in r",
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    result = {
        "schema": "spontaneous_organization_round3_E6_v1",
        "scope": {
            "finite_models": True,
            "exact_arithmetic": True,
            "physical_lift": False,
            "novelty_claim": False,
        },
        "baseline_separation": baseline_section(),
        "external_vs_internal": external_internal_section(),
        "control_tokens": control_token_section(),
        "structure_reuse": structure_reuse_section(),
    }

    here = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(here, "data", "e6_results.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")
    print(f"wrote {out_path}")
    print("E6 run_study: all assertions passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
