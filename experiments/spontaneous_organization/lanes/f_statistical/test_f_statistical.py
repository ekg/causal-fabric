"""Pytest suite for Lane F exact/symbolic statistical family study."""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

LANE = Path(__file__).resolve().parent
if str(LANE) not in sys.path:
    sys.path.insert(0, str(LANE))

import f_core as fc  # noqa: E402
import f_study  # noqa: E402
import check_f_statistical as checker  # noqa: E402


def _goal_world(w):
    return lambda st: fc.generational_goal(st, w.neighbors)


def test_calibration_path6_counts():
    w = fc.build_world("path", 6)
    gfn = _goal_world(w)
    wc5 = fc.word_counts(w, 5, gfn)
    wc6 = fc.word_counts(w, 6, gfn)
    assert (wc5["total"], wc5["goal"]) == (80, 10)
    assert wc5["goal_fraction"] == Fraction(1, 8)
    assert (wc6["total"], wc6["goal"]) == (160, 35)
    assert wc6["goal_fraction"] == Fraction(7, 32)


def test_path6_L6_terminal_and_all_scaffold():
    w = fc.build_world("path", 6)
    words = fc.enumerate_words(w, 6, _goal_world(w))
    assert len(words) == 160
    assert sum(1 for _wd, st, _g in words if not fc.enabled_actions(w, st)) == 160
    assert sum(1 for _wd, _st, g in words if g) == 35
    assert sum(1 for _wd, st, _g in words if all(v == fc.SCAF for v in st)) == 5


def test_star_goal_impossible_topologically():
    for n in range(3, 11):
        assert fc.longest_simple_path_len(fc.neighbors_of("star", n)) == 3
    w = fc.build_world("star", 6)
    wc = fc.word_counts(w, 5, _goal_world(w))
    assert wc["total"] == 1920 and wc["goal"] == 0


def test_threshold_and_resource_negative_regimes():
    for kw in ({"theta": 3}, {"raw_sites": (0,)}):
        w = fc.build_world("path", 6, **kw)
        for L in (5, 6):
            wc = fc.word_counts(w, L, _goal_world(w))
            assert wc["total"] == 0 and wc["goal"] == 0
    w = fc.build_world("path", 6, allow_catalyze=False)
    for L in (5, 6):
        assert fc.word_counts(w, L, _goal_world(w))["goal"] == 0
    w = fc.build_world("path", 6, role_rule="scaffold_only")
    wc = fc.word_counts(w, 5, _goal_world(w))
    assert (wc["total"], wc["goal"]) == (17, 1)


def test_choice_laws_path_and_cycle():
    w = fc.build_world("path", 6)
    p = fc.choice_probabilities(w, 5, _goal_world(w))
    assert p["word"] == p["event_uniform"] == p["site_uniform"] == Fraction(1, 8)
    w = fc.build_world("cycle", 6)
    p6 = fc.choice_probabilities(w, 6, _goal_world(w))
    assert p6["word"] == Fraction(53, 156)
    assert p6["event_uniform"] == Fraction(11, 32)
    assert p6["site_uniform"] == Fraction(11, 32)


def test_scaling_polynomials():
    rows_star = [(n, t) for n, t, _g in [
        (5, 384, 0), (6, 1920, 0), (7, 5760, 0), (8, 13440, 0),
        (9, 26880, 0), (10, 48384, 0), (11, 80640, 0), (12, 126720, 0)]]
    fit = f_study._poly_fit(rows_star)
    assert fit is not None and fit["ok"]
    import sympy as sp
    n = sp.symbols("n")
    assert int(sp.sympify(fit["expr"]).subs(n, 12)) == 126720
    rows_c = [(5, 2340, 936), (6, 19680, 7728), (7, 91320, 34440),
              (8, 299520, 109440), (9, 785820, 280560), (10, 1767360, 620256),
              (11, 3553200, 1230768), (12, 6560640, 2249280)]
    fit_g = f_study._poly_fit([(nn, g) for nn, _t, g in rows_c])
    assert fit_g is not None
    assert int(sp.sympify(fit_g["expr"]).subs(n, 10)) == 620256
    assert int(sp.sympify(fit_g["expr"]).subs(n, 12)) == 2249280


def test_complete_graph_exact_extinction_and_stationary():
    e = f_study.complete_E1(Fraction(2, 6), 6)
    assert e == Fraction(1705, 486)
    assert float(e) == pytest.approx(3.5082304526748973, rel=1e-12)
    # monotone in c and n
    assert f_study.complete_E1(Fraction(1, 10), 10) < f_study.complete_E1(Fraction(2, 10), 10)
    pi = f_study.stationary_nucleation_complete(6, Fraction(1, 12), Fraction(1, 20))
    assert sum(pi) == 1
    assert pi[0] == Fraction(27000000, 38784503)
    assert sum(pi[3:]) == Fraction(984503, 38784503)
    # eps=0 reduces to absorbing empty state
    pi0 = f_study.stationary_nucleation_complete(6, Fraction(1, 12), Fraction(0))
    assert pi0 == [Fraction(1)] + [Fraction(0)] * 6


def test_star_ladder_exact():
    N1 = f_study.star_expect(1, Fraction(1))
    assert N1[(1, 0)] == Fraction(3, 2) and N1[(0, 1)] == Fraction(3, 2)
    N4 = f_study.star_expect(4, Fraction(1))
    assert float(N4[(1, 0)]) == pytest.approx(3.5494505494505493, rel=1e-12)


def test_path_contact_exact_small():
    e = f_study.cp_absorb_time(4, Fraction(2), fc.graph_edges("path", 4), True)
    assert float(e) == pytest.approx(7.154391891891892, rel=1e-12)
    assert f_study.cp_absorb_time(5, Fraction(2), fc.graph_edges("path", 5), True) > e


def test_disturbance_hitting_probability():
    r = f_study.disturbance_hitting_prob_path4(Fraction(1))
    assert r["h"] == Fraction(6139, 23860)
    r2 = f_study.disturbance_hitting_prob_path4(Fraction(1, 2))
    assert r2["h"] == Fraction(3223, 7122)
    rq = f_study.disturbance_hitting_prob_path4(Fraction(1, 4))
    assert rq["h"] > Fraction(1, 2) > r2["h"]


def test_checker_passes_and_rejects_tamper():
    results = json.loads((LANE / "results.json").read_text(encoding="utf-8"))
    v = checker.verify(results)
    assert v["ok"], v["checks_failed"]
    assert v["checks_total"] >= 40
    t = checker.tamper_probes(results)
    assert t["tamper_rejected"] == t["tamper_total"]
    assert t["tamper_missed"] == []
