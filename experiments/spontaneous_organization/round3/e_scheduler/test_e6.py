#!/usr/bin/env python3
"""Pytest checks for Round 3 E6 exact finite models."""
from __future__ import annotations

from fractions import Fraction
import json
import os
import re
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from e6_core import (
    conditional_law,
    doob_kernel,
    doob_state_kl_contributions,
    fixed_horizon_law_summary,
    fstr,
    goal_law,
    histories,
    kl_equal_log2,
    law_dicts,
    make_w_charge,
    make_w_depth,
    make_w_flag,
    make_w_flag_build,
    make_w_ladder,
    make_w_raw,
    make_w_reuse,
    make_w_site,
    make_w_tri,
    normalized_law_dicts,
    policy_goal_law,
    raw_weight_dicts,
    records_with_uniform,
    state_kernel,
    uniform_ue_kernel,
)


def prepared(world, length):
    recs = records_with_uniform(histories(world, length), world)
    laws = law_dicts(recs)
    goal_map = {r["word"]: r["goal"] for r in recs}
    return recs, laws, goal_map


def test_w_tri_baselines_and_plan_costs():
    w = make_w_tri()
    recs, laws, gm = prepared(w, 2)
    q = {k: goal_law(laws[k], gm) for k in laws}
    assert q == {"P_UE": Fraction(2, 3), "P_US": Fraction(5, 8), "P_UH": Fraction(3, 5)}
    assert q["P_UH"] < q["P_US"] < q["P_UE"]
    assert len(recs) == 5
    for k in laws:
        cond = conditional_law(laws[k], gm)
        assert kl_equal_log2(cond, laws[k], Fraction(1, q[k]))
    plan = {("a", "a'"): Fraction(1)}
    assert kl_equal_log2(plan, laws["P_UE"], Fraction(3))
    assert kl_equal_log2(plan, laws["P_US"], Fraction(4))
    assert kl_equal_log2(plan, laws["P_UH"], Fraction(5))


def test_site_ordering_is_not_universal():
    tri = make_w_tri()
    _, laws_t, gm_t = prepared(tri, 2)
    site = make_w_site()
    _, laws_s, gm_s = prepared(site, 2)
    assert goal_law(laws_t["P_US"], gm_t) < goal_law(laws_t["P_UE"], gm_t)
    assert goal_law(laws_s["P_US"], gm_s) > goal_law(laws_s["P_UE"], gm_s)
    assert laws_s["P_UE"] == laws_s["P_UH"]


def test_external_vs_internal_state_feedback_gap():
    w = make_w_raw()
    recs, laws, gm = prepared(w, 2)
    q = goal_law(laws["P_UE"], gm)
    assert q == Fraction(3, 4)

    def ext(state, word):
        if word == ():
            return {"a": Fraction(2, 3), "b": Fraction(1, 3)}
        if word == ("a",):
            return {"a": Fraction(1, 2), "b": Fraction(1, 2)}
        return {"a": Fraction(1), "b": Fraction(0)}

    pg, law = policy_goal_law(w, ext, length=2)
    assert pg == 1
    assert kl_equal_log2(law, laws["P_UE"], Fraction(4, 3))
    # consistent state feedback needs r=1, yielding delta_aa at 2 bits
    r1 = state_kernel(lambda s: {"a": Fraction(1), "b": Fraction(0)})
    pg1, law1 = policy_goal_law(w, r1, length=2)
    assert pg1 == 1
    assert kl_equal_log2(law1, laws["P_UE"], Fraction(4))
    # r<1 cannot force the goal
    r3 = state_kernel(lambda s: {"a": Fraction(3, 4), "b": Fraction(1, 4)})
    pg3, _ = policy_goal_law(w, r3, length=2)
    assert pg3 == Fraction(15, 16) < 1
    # time-indexed open-loop can force at 1 bit
    def ti(r1, r2):
        return lambda s, word: {"a": r1 if not word else r2, "b": 1 - (r1 if not word else r2)}

    pgt, lawt = policy_goal_law(w, ti(Fraction(1), Fraction(1, 2)), length=2)
    assert pgt == 1
    assert kl_equal_log2(lawt, laws["P_UE"], Fraction(2))


def test_flag_closes_gap_with_same_uniform_word_law():
    wf = make_w_flag()
    recs, laws, gm = prepared(wf, 2)
    assert goal_law(laws["P_UE"], gm) == Fraction(3, 4)
    assert all(laws["P_UE"][w] == Fraction(1, 4) for w in laws["P_UE"])
    pg, law = policy_goal_law(wf, doob_kernel(wf), length=2)
    assert pg == 1
    assert kl_equal_log2(law, laws["P_UE"], Fraction(4, 3))
    assert kl_equal_log2(law, laws["P_UE"], Fraction(1, Fraction(3, 4)))


def test_depth_uh_not_consistent_state_feedback():
    wd = make_w_depth()
    recs, laws, gm = prepared(wd, 2)
    assert goal_law(laws["P_UE"], gm) == Fraction(3, 4)
    assert goal_law(laws["P_UH"], gm) == Fraction(2, 3)
    # state 0 reached at depth 0 and depth 1 with different UH conditionals
    def pdist(prefix, key):
        m = [r for r in recs if r["word"][: len(prefix)] == prefix and len(r["word"]) > len(prefix)]
        tot = sum(r[key] for r in m)
        out = {}
        for r in m:
            out[r["word"][len(prefix)]] = out.get(r["word"][len(prefix)], Fraction(0)) + r[key] / tot
        return out

    assert pdist((), "P_UH") == {"a": Fraction(2, 3), "b": Fraction(1, 3)}
    assert pdist(("a",), "P_UH") == {"a": Fraction(1, 2), "b": Fraction(1, 2)}
    assert pdist((), "P_UE") == pdist(("a",), "P_UE") == {"a": Fraction(1, 2), "b": Fraction(1, 2)}
    # initial state is revisited
    assert recs[0]["prefix_states"][0] == recs[0]["prefix_states"][1]


def test_flag_build_adds_forced_event_not_kl():
    wfb = make_w_flag_build()
    _, laws, gm = prepared(wfb, 3)
    assert goal_law(laws["P_UE"], gm) == Fraction(3, 4)
    pg, law = policy_goal_law(wfb, doob_kernel(wfb), length=3)
    assert pg == 1
    assert kl_equal_log2(law, laws["P_UE"], Fraction(4, 3))
    goal_words = [r["word"] for r in records_with_uniform(histories(wfb, 3), wfb) if r["goal"]]
    assert all(w[0] == "mark" and len(w) == 3 for w in goal_words)
    states_fb = sorted({s for r in records_with_uniform(histories(wfb, 3), wfb) for s in r["prefix_states"]})
    assert states_fb == [(0,), (1,), (2,), (3,), (4,), (5,)]


def test_w_flag_five_states_and_phase_accounting():
    wf = make_w_flag()
    recs = records_with_uniform(histories(wf, 2), wf)
    states = sorted({s for r in recs for s in r["prefix_states"]})
    assert states == [(0,), (1,), (2,), (3,), (4,)]
    assert wf.enabled((0,)) == ("a1", "b1")
    assert wf.enabled((1,)) == ("a2", "b2")
    assert wf.enabled((2,)) == ("fail", "rescue")
    assert sum(1 for s in states if wf.enabled(s)) == 3
    assert sum(1 for s in states if wf.is_terminal(s)) == 2
    phases = doob_state_kl_contributions(wf)
    assert [p["state"] for p in phases] == [(0,), (1,), (2,)]
    assert [p["visit_probability"] for p in phases] == [Fraction(1), Fraction(2, 3), Fraction(1, 3)]
    assert [(p["conditional_KL_R"], p["conditional_KL_D"]) for p in phases] == [
        (Fraction(32, 27), 3),
        (Fraction(1), 2),
        (Fraction(2), 1),
    ]
    assert Fraction(4, 3) ** 3 == Fraction(64, 27) == 2 * Fraction(32, 27)
    with open(os.path.join(HERE, "data", "e6_results.json"), encoding="utf-8") as f:
        data = json.load(f)
    flag = data["external_vs_internal"]["W_flag"]
    assert flag["state_count"] == 5
    assert flag["decision_state_count"] == 3
    assert flag["terminal_state_count"] == 2
    assert sorted(flag["state_structure"]) == ["0", "1", "2", "3", "4"]
    assert flag["state_structure"]["0"]["role"] == "initial_decision"
    assert flag["state_structure"]["0"]["enabled_actions"] == ["a1", "b1"]
    oba = flag["one_bit_accounting"]
    assert oba["raw_state_count"] == 5
    assert oba["decision_state_count"] == 3
    assert oba["ceil_log2_state_count"] == 3
    assert oba["ceil_log2_decision_state_count"] == 2
    assert oba["first_event_memory_distinction_bits"] == 1
    assert oba["initial_decision_phase_separate"] is True
    assert oba["initial_phase_conditional_KL_R"] == "32/27"
    assert oba["initial_phase_conditional_KL_D"] == 3
    decomp = flag["doob_kl_phase_decomposition"]
    assert decomp["state_0_initial_decision"]["visit_probability"] == "1"
    assert decomp["state_1_first_event_memory_a1"]["visit_probability"] == "2/3"
    assert decomp["state_2_first_event_memory_b1"]["visit_probability"] == "1/3"
    assert decomp["state_0_initial_decision"]["conditional_KL_R"] == "32/27"
    assert decomp["state_0_initial_decision"]["conditional_KL_D"] == 3
    assert decomp["state_2_first_event_memory_b1"]["contribution_bits_exact"] == "1/3"
    assert decomp["total_exact"] == "log2(4/3)"


def test_ladder_token_bound_tight():
    for L, k in ((4, 2), (3, 3)):
        w = make_w_ladder(L, k)
        _, laws, gm = prepared(w, None)
        q = goal_law(laws["P_UE"], gm)
        assert q == Fraction(1, k ** L)
        cond = conditional_law(laws["P_UE"], gm)
        assert kl_equal_log2(cond, laws["P_UE"], Fraction(k ** L))
        # exactly one goal word of length L; each stage has k enabled events
        goal_words = [r for r in records_with_uniform(histories(w, None), w) if r["goal"]]
        assert len(goal_words) == 1 and len(goal_words[0]["word"]) == L


def test_charge_rule_relative_build_events():
    vals = {}
    for mode in ("inc", "set"):
        w = make_w_charge(4, 2, mode)
        _, laws, gm = prepared(w, None)
        q = goal_law(laws["P_UE"], gm)
        assert q == Fraction(1, 16)
        gw = [r["word"] for r in records_with_uniform(histories(w, None), w) if r["goal"]]
        assert len(gw) == 1
        vals[mode] = (sum(1 for a in gw[0] if a == "charge"), kl_equal_log2(conditional_law(laws["P_UE"], gm), laws["P_UE"], Fraction(16)))
    assert vals["inc"] == (4, True)
    assert vals["set"] == (1, True)


def test_reuse_credit_amortizes_with_r():
    for r in range(1, 6):
        w = make_w_reuse(r)
        _, laws, gm = prepared(w, None)
        q = goal_law(laws["P_UE"], gm)
        assert q == Fraction(1, 2) + Fraction(1, 2 ** (r + 1))
        assert goal_law(laws["P_US"], gm) == q
        assert goal_law(laws["P_UH"], gm) == Fraction(2, r + 2)
        pg, law = policy_goal_law(w, doob_kernel(w))
        assert pg == 1
        assert kl_equal_log2(law, laws["P_UE"], Fraction(1, q))
        # credit 2^r, build cost 2, net 2^(r-1)
        assert Fraction(2 ** r) / Fraction(2) == Fraction(2 ** (r - 1))


def test_fixed_horizon_early_termination_ladder4():
    w = make_w_ladder(4, 2)
    recs = records_with_uniform(histories(w, 4), w)
    assert len(recs) == 2
    goal_words = [r["word"] for r in recs if r["goal"]]
    assert goal_words == [("good_0", "good_1", "good_2", "good_3")]
    raw = raw_weight_dicts(recs)
    assert raw["completion_mass"] == {
        "P_UE": Fraction(1, 8),
        "P_US": Fraction(1, 8),
        "P_UH": Fraction(1),
    }
    assert raw["is_probability_law"] == {"P_UE": False, "P_US": False, "P_UH": True}
    # law_dicts default returns raw subprobability weights without crashing
    laws_raw = law_dicts(recs)
    assert laws_raw == raw["weights"]
    assert sum(laws_raw["P_UE"].values(), Fraction(0)) == Fraction(1, 8)
    assert sum(laws_raw["P_US"].values(), Fraction(0)) == Fraction(1, 8)
    # normalize=True returns completion-conditioned probability laws
    laws_norm = law_dicts(recs, normalize=True)
    assert laws_norm == normalized_law_dicts(recs)
    for key in ("P_UE", "P_US", "P_UH"):
        assert sum(laws_norm[key].values(), Fraction(0)) == 1
        assert all(p == Fraction(1, 2) for p in laws_norm[key].values())
    gm = {r["word"]: r["goal"] for r in recs}
    assert goal_law(laws_norm["P_UE"], gm) == Fraction(1, 2)
    cond = conditional_law(laws_norm["P_UE"], gm)
    assert cond == {goal_words[0]: Fraction(1)}
    assert kl_equal_log2(cond, laws_norm["P_UE"], Fraction(2))
    summary = fixed_horizon_law_summary(w, 4)
    assert summary["raw"]["completion_mass"]["P_UE"] == Fraction(1, 8)
    assert summary["normalized_goal_mass"]["P_UE"] == Fraction(1, 2)
    assert summary["normalized_goal_conditional"]["P_UE"] == {goal_words[0]: Fraction(1)}
    # terminal-history model remains a probability law: q=1/16, KL log2 16
    term = records_with_uniform(histories(w, None), w)
    assert len(term) == 5
    laws_t = law_dicts(term)
    gm_t = {r["word"]: r["goal"] for r in term}
    assert sum(laws_t["P_UE"].values(), Fraction(0)) == 1
    assert goal_law(laws_t["P_UE"], gm_t) == Fraction(1, 16)
    cond_t = conditional_law(laws_t["P_UE"], gm_t)
    assert cond_t == {goal_words[0]: Fraction(1)}
    assert kl_equal_log2(cond_t, laws_t["P_UE"], Fraction(16))
    with open(os.path.join(HERE, "data", "e6_results.json"), encoding="utf-8") as f:
        data = json.load(f)
    block = data["fixed_horizon_early_termination_ladder4"]
    assert block["completion_mass"] == {"P_UE": "1/8", "P_US": "1/8", "P_UH": "1"}
    assert block["is_probability_law"] == {"P_UE": False, "P_US": False, "P_UH": True}
    assert block["word_weights"]["good_0 good_1 good_2 good_3"]["P_UE"] == "1/16"
    assert block["normalized_law"]["P_UE"]["good_0 good_1 good_2 good_3"] == "1/2"
    assert block["normalized_goal_conditional_law"]["P_UE"] == {"good_0 good_1 good_2 good_3": "1"}
    assert block["terminal_history_comparison"]["q"]["P_UE"] == "1/16"
    assert block["terminal_history_comparison"]["forcing_KL_is_log2"] == "16"


def test_law_dicts_subprobability_and_normalize():
    recs = [
        {"word": ("x",), "P_UE": Fraction(3, 16), "P_US": Fraction(1, 16), "P_UH": Fraction(1, 2)},
        {"word": ("y",), "P_UE": Fraction(1, 16), "P_US": Fraction(1, 16), "P_UH": Fraction(1, 2)},
    ]
    raw = raw_weight_dicts(recs)
    assert raw["completion_mass"] == {
        "P_UE": Fraction(1, 4),
        "P_US": Fraction(1, 8),
        "P_UH": Fraction(1),
    }
    assert raw["is_probability_law"] == {"P_UE": False, "P_US": False, "P_UH": True}
    assert law_dicts(recs) == raw["weights"]
    norm = law_dicts(recs, normalize=True)
    assert norm["P_UE"] == {("x",): Fraction(3, 4), ("y",): Fraction(1, 4)}
    assert norm["P_US"] == {("x",): Fraction(1, 2), ("y",): Fraction(1, 2)}
    assert normalized_law_dicts(recs) == norm
    # mass > 1 is rejected
    bad = [
        {"word": ("x",), "P_UE": Fraction(3, 4), "P_US": Fraction(1, 2), "P_UH": Fraction(1, 2)},
        {"word": ("y",), "P_UE": Fraction(3, 4), "P_US": Fraction(1, 2), "P_UH": Fraction(1, 2)},
    ]
    with pytest.raises(AssertionError):
        raw_weight_dicts(bad)
    with pytest.raises(AssertionError):
        law_dicts(bad)
    with pytest.raises(ValueError):
        raw_weight_dicts([])


def test_fixed_horizon_tamper_probes_rejected():
    import check_e6

    with open(os.path.join(HERE, "data", "e6_results.json"), encoding="utf-8") as f:
        data = json.load(f)
    block = data["fixed_horizon_early_termination_ladder4"]
    assert check_e6.validate_fixed_horizon_block(block) == []
    n_probes, n_rejected, not_rejected = check_e6.run_fixed_horizon_tamper_probes(block)
    assert n_probes >= 5
    assert n_rejected == n_probes
    assert not_rejected == []
    bad_mass = json.loads(json.dumps(block))
    bad_mass["completion_mass"]["P_UE"] = "1"
    assert check_e6.validate_fixed_horizon_block(bad_mass) != []
    bad_law = json.loads(json.dumps(block))
    bad_law["normalized_law"]["P_UE"] = {w: v["P_UE"] for w, v in bad_law["word_weights"].items()}
    assert check_e6.validate_fixed_horizon_block(bad_law) != []


def test_data_json_and_checker_pass():
    assert os.path.exists(os.path.join(HERE, "data", "e6_results.json"))
    with open(os.path.join(HERE, "data", "e6_results.json"), encoding="utf-8") as f:
        data = json.load(f)
    assert data["schema"] == "spontaneous_organization_round3_E6_v1"
    assert data["scope"]["exact_arithmetic"] is True
    assert data["scope"]["physical_lift"] is False
    assert data["baseline_separation"]["W_tri"]["q"] == {"P_UE": "2/3", "P_US": "5/8", "P_UH": "3/5"}
    assert data["baseline_separation"]["W_tri"]["q_order"] == "P_UH < P_US < P_UE"
    assert data["baseline_separation"]["ordering_counterexample"]["W_tri"] == "q_UH=3/5 < q_US=5/8 < q_UE=2/3"
    assert data["external_vs_internal"]["W_flag"]["state_count"] == 5
    assert data["external_vs_internal"]["W_flag_build"]["state_count"] == 6
    assert data["structure_reuse"]["worlds"]["5"]["net_credit_is_log2"] == "16"
    fh = data["fixed_horizon_early_termination_ladder4"]
    assert fh["completion_mass"] == {"P_UE": "1/8", "P_US": "1/8", "P_UH": "1"}
    assert fh["terminal_history_comparison"]["q"]["P_UE"] == "1/16"
    proc = subprocess.run(
        [sys.executable, "check_e6.py"],
        cwd=HERE,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "failures=0" in proc.stdout
    m = re.search(r"tamper_probes=(\d+) tamper_rejected=(\d+)", proc.stdout)
    assert m is not None, proc.stdout
    assert m.group(1) == m.group(2) and int(m.group(1)) >= 5


def test_no_undocumented_floats():
    with open(os.path.join(HERE, "data", "e6_results.json"), encoding="utf-8") as f:
        data = json.load(f)
    bad = []

    def scan(obj, path=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                scan(v, f"{path}.{k}" if path else k)
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                scan(v, f"{path}[{i}]")
        elif isinstance(obj, float):
            if not path.endswith("_bits_approx"):
                bad.append(path)

    scan(data)
    assert bad == []
