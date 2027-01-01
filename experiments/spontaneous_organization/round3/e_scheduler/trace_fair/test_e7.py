"""pytest tests for E7 core witnesses and exact calculations."""

import json
from fractions import Fraction
from pathlib import Path

import pytest

import e7_core as C

HERE = Path(__file__).resolve().parent


def test_witnesses_globally_independent_where_required():
    for maker in (C.W_GF2, C.W_ESF3, C.W_EWF3, C.W_inhom, C.W_REV1):
        w = maker()
        assert C.global_independence_sound(w["T"], w["actions"], [("a", "b")], w["start"]) is True


def test_gf2_two_of_six_linearizations_gf_fair():
    w = C.W_GF2()
    T, s, A, sites = w["T"], w["start"], w["actions"], w["sites"]
    tau = ["aabb", "abab", "abba", "baab", "baba", "bbaa"]
    sts = {x: C.periodic_fairness(T, s, x, sites, A) for x in tau}
    fair = {x for x in tau if sts[x]["gf_state"]}
    assert fair == {"abab", "baba"}
    assert all(sts[x]["esf"] and sts[x]["ewf"] for x in tau)


def test_esf_and_ewf_separate_across_linearizations():
    w = C.W_ESF3()
    T, s, A, sites = w["T"], w["start"], w["actions"], w["sites"]
    ab = C.periodic_fairness(T, s, "ab", sites, A)
    ba = C.periodic_fairness(T, s, "ba", sites, A)
    assert ab["esf"] is True and ba["esf"] is False
    assert ab["ewf"] and ba["ewf"]
    assert ab["ensite"] is True and ba["ensite"] is False

    w = C.W_EWF3()
    T, s, A, sites = w["T"], w["start"], w["actions"], w["sites"]
    ab = C.periodic_fairness(T, s, "ab", sites, A)
    ba = C.periodic_fairness(T, s, "ba", sites, A)
    assert ab["ewf"] is True and ba["ewf"] is False
    assert not ab["esf"] and not ba["esf"]


def test_gouda_state_pair_gf_does_not_imply_event_or_site_sf():
    w = C.W_D5_parallel()
    st = C.periodic_fairness(w["T"], w["start"], "a", w["sites"], w["actions"])
    assert st["gf_state"] is True
    assert st["gf_action"] is False
    assert st["esf"] is False and st["ewf"] is False
    assert st["ensite"] is False and st["sitefair"] is False
    same = {"a": "S1", "b": "S1"}
    st2 = C.periodic_fairness(w["T"], w["start"], "a", same, w["actions"])
    assert st2["gf_state"] is True and st2["ensite"] is True and st2["sitefair"] is True


def test_winhom_exact_laws_and_lifts():
    w = C.W_inhom()
    T, s, A = w["T"], w["start"], w["actions"]
    H = C.legal_words(T, A, complete=True, start=s)
    assert H == ["ab", "ac", "ba"]
    classes, _ = C.operational_trace_classes(T, s, H)
    assert sorted(classes) == sorted([["ac"], ["ab", "ba"]])
    law = C.law_summary(T, s, H, classes)
    assert law["pe_word"] == {"ab": Fraction(1, 4), "ac": Fraction(1, 4), "ba": Fraction(1, 2)}
    assert law["P_E_total"] == 1
    ep = C.event_probs(law, ["ab", "ba"])
    assert ep["P_E"] == Fraction(3, 4)
    assert ep["P_W"] == Fraction(2, 3)
    assert ep["P_T"] == Fraction(1, 2)
    assert (law["pe_word"]["ab"] / (law["pe_word"]["ab"] + law["pe_word"]["ba"])) == Fraction(1, 3)
    assert C.c0_neff(law["pe_word"], ["ab", "ba"])["N_eff"] == Fraction(3, 2)
    assert C.c0_neff(law["pt_uniform_word"], ["ab", "ba"])["N_eff"] == 2
    assert C.c0_neff(law["pt_atomic_word"], ["ab", "ba"])["N_eff"] == 1


def test_mixed_ever_hit_is_not_trace_invariant():
    w = C.W_inhom()
    T, s, A = w["T"], w["start"], w["actions"]
    H = C.legal_words(T, A, complete=True, start=s)
    classes, _ = C.operational_trace_classes(T, s, H)
    law = C.law_summary(T, s, H, classes)
    ep = C.event_probs(law, ["ba"])  # state 01 is visited only by ba
    assert ep["trace_invariant"] is False
    assert ep["P_T"] is None
    assert ep["P_E"] == Fraction(1, 2)
    assert ep["P_W"] == Fraction(1, 3)
    assert ep["P_T_uniform_lift"] == Fraction(1, 4)


def test_rev1_reversal_pt_vs_pe():
    w = C.W_REV1()
    T, s, A = w["T"], w["start"], w["actions"]
    H = C.legal_words(T, A, L=2, start=s)
    classes, _ = C.operational_trace_classes(T, s, H)
    assert len(H) == 9 and len(classes) == 6
    law = C.law_summary(T, s, H, classes)
    A_words = ["aa", "bb", "cc"]
    B_words = ["ab", "ba", "ac", "ca"]
    eA = C.event_probs(law, A_words)
    eB = C.event_probs(law, B_words)
    assert eA["P_T"] == Fraction(1, 2) and eB["P_T"] == Fraction(1, 3)
    assert eA["P_E"] == Fraction(1, 3) and eB["P_E"] == Fraction(4, 9)
    assert eA["P_T"] > eB["P_T"] and eA["P_E"] < eB["P_E"]


def test_t1_formula_and_direct_k2_k3():
    for k in (2, 3, 4):
        w = C.W_T1(k)
        T, s, A = w["T"], w["start"], w["actions"]
        H = C.legal_words(T, A, complete=True, start=s)
        classes, _ = C.operational_trace_classes(T, s, H)
        law = C.law_summary(T, s, H, classes)
        goal = [x for x in H if C.run_word(T, s, x) == "1" * k]
        ep = C.event_probs(law, goal)
        import math
        assert len(H) == sum(math.factorial(k) // math.factorial(j) for j in range(k + 1))
        assert len(classes) == 2 ** k
        assert ep["P_E"] == Fraction(1, k + 1)
        assert ep["P_T"] == Fraction(1, 2 ** k)
        assert ep["P_W"] == Fraction(math.factorial(k), len(H))


def test_site_fair_stutter_schedule_t5():
    import run_e7
    w = C.W_T5()
    states, events = run_e7.simulate_site_schedule(
        w["T"], w["start"], w["sites"], w["actions"], ["S1", "S2", "S2"], 4)
    assert "2" not in states
    assert events[:6] == [None, "r", "r", None, "r", "r"]


def test_bounded_searches_quick():
    r = C.search_one_state_reversal(Lmax=2)
    assert r["first"]["L"] == 2
    assert r["first"]["P_T_A"] == "1/2" and r["first"]["P_T_B"] == "1/3"
    assert r["first"]["P_E_A"] == "1/3" and r["first"]["P_E_B"] == "4/9"
    s = C.search_fairness_noninvariance(ns=(2, 3), Lmax=4)
    assert {"esf", "ewf", "gf_state", "ensite"} <= set(s["first_witness"])
    assert s["sitefair_differences"] == 0
    assert s["uncond_event_differences"] == 0
