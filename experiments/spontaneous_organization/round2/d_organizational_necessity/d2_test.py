#!/usr/bin/env python3
"""Pytest tests for D2 minimal self-maintaining organization computations."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import d2_exhaustive as EX  # noqa: E402
import d2_model as M  # noqa: E402
import d2_study as S  # noqa: E402
import d2_worlds as W  # noqa: E402


def cores(W_: M.World, sets):
    return [[W_.site_names[i] for i in sorted(s)] for s in S.sorted_core_sets(sets)]


def test_semantics_one_site_write_and_zero_raw():
    worlds = W.build_worlds()
    for w in worlds.values():
        for e in w.events:
            assert e.write in e.footprint
            assert e.footprint.count(e.write) == 1
        for i in range(w.n):
            assert 0 in w.alphabet_sets[i]
            assert 0 not in w.active_values[i]
        for x in w.states:
            for e, y in w.enabled_events(x):
                diff = [i for i in range(w.n) if x[i] != y[i]]
                assert diff == [] or diff == [e.write]


def test_mutual_two_role_exact():
    w = W.build_mutual_two_role()
    assert cores(w, M.minimal_cores(w, M.regenerative_closure, range(w.n))) == [["A", "B"]]
    assert cores(w, M.minimal_cores(w, M.type_closure, range(w.n))) == [["A", "B"]]
    assert cores(w, M.minimal_repair_cores(w, range(w.n))) == [["A", "B"]]
    K = frozenset({0, 1})
    assert M.guarded_local(w, K) and M.guarded_global(w, K)
    rep = M.one_shot_repair_core(w, K)
    assert rep["ok"] and rep["worst_cost"] == 1 and rep["n_cases"] == 2
    dc = M.d_closure_analysis(w, K)
    assert dc["closed"] is False and dc["attr_size"] == 3
    assert dc["failure_witness"] == {
        "from": [0, 1],
        "damage_site": 1,
        "damage_site_name": "B",
        "to": [0, 0],
    }
    zero = (0, 0)
    assert w.enabled_events(zero) == ()
    assert not any(
        s[0] == 1 and s[1] == 1 for s in w.reachable_from(zero)
    )
    assert cores(w, M.minimal_rule_ablation_core_cuts(w, range(w.n))) == [["A"], ["B"]]
    assert cores(
        w,
        M.minimal_state_ablation_cuts(
            w, (1, 1), lambda s: s[0] == 1 and s[1] == 1
        ),
    ) == [["A", "B"]]


def test_same_type_three_tokens_exact():
    w = W.build_same_type_three_tokens()
    rc = M.minimal_cores(w, M.regenerative_closure, range(w.n))
    assert cores(w, rc) == [["R0", "R1"], ["R0", "R2"], ["R1", "R2"]]
    inter = set.intersection(*[set(x) for x in rc])
    assert inter == set()
    assert cores(w, M.minimal_cores(w, M.leak_free, range(w.n))) == [
        ["R0", "R1", "R2"]
    ]
    for K in rc:
        assert M.one_shot_repair_core(w, K)["ok"]
        assert M.d_closure_analysis(w, K)["closed"] is False
    assert cores(w, M.minimal_rule_ablation_core_cuts(w, range(w.n))) == [
        ["R0", "R1"],
        ["R0", "R2"],
        ["R1", "R2"],
    ]
    # predicate strength matters: '>=1 active' is not repair-closed
    t1 = M.repair_analysis(w, [s for s in w.states if sum(s) >= 1], range(w.n))
    t2 = M.repair_analysis(w, [s for s in w.states if sum(s) >= 2], range(w.n))
    assert t1["ok"] is False and t1["n_unrecoverable"] == 3
    assert t2["ok"] is True and t2["worst_cost"] == 1


def test_bootstrap_marker_exact():
    w = W.build_bootstrap_marker()
    rc = M.minimal_cores(w, M.regenerative_closure, range(w.n))
    assert cores(w, rc) == [["A", "B"]]
    assert all(0 not in K for K in rc)  # M is in no minimal core
    rg = M.minimal_cores(
        w,
        lambda ww, K: M.regenerative_closure(ww, K) and M.guarded_local(ww, K),
        range(w.n),
    )
    assert cores(w, rg) == [["A", "B"]]
    assert M.one_shot_repair_core(w, frozenset({1, 2}))["ok"]
    # M forced raw at x0 blocks AB formation
    assert not any(
        s[1] == 1 and s[2] == 1 for s in w.reachable_from((0, 0, 0))
    )
    # M can be released once AB exists
    assert (0, 1, 1) in w.reachable_from((1, 0, 0))
    # predicate artifacts
    ab_fn = lambda s: s[1] == 1 and s[2] == 1
    abm_fn = lambda s: s[0] == 1 and s[1] == 1 and s[2] == 1
    assert M.repair_analysis(w, [s for s in w.states if ab_fn(s)], range(w.n))["ok"]
    abm_rep = M.repair_analysis(w, [s for s in w.states if abm_fn(s)], range(w.n))
    assert abm_rep["ok"] is False
    assert abm_rep["first_failure"]["damage_site_name"] == "M"
    cuts_all3 = M.minimal_state_ablation_cuts(w, (1, 1, 1), ab_fn)
    cuts_m0 = M.minimal_state_ablation_cuts(w, (0, 1, 1), ab_fn)
    cuts_abm = M.minimal_state_ablation_cuts(w, (1, 1, 1), abm_fn)
    assert cores(w, cuts_all3) == [["M", "A", "B"]]
    assert cores(w, cuts_m0) == [["A", "B"]]
    assert cores(w, cuts_abm) == [["M"]]
    # rule ablation: M is not necessary; A and B are
    assert cores(w, M.minimal_rule_ablation_core_cuts(w, range(w.n))) == [["A"], ["B"]]
    assert M.minimal_cores(
        M.rule_ablation(w, {0}), M.regenerative_closure, range(w.n)
    )
    # guardedness: local holds for AB, global fails because seed_A reads M
    K = frozenset({1, 2})
    assert M.guarded_local(w, K) is True
    assert M.guarded_global(w, K) is False


def test_two_independent_cycles_exact():
    w = W.build_two_independent_cycles()
    rc = M.minimal_cores(w, M.regenerative_closure, range(w.n))
    assert cores(w, rc) == [["A", "B"], ["C", "D"]]
    assert set.intersection(*[set(x) for x in rc]) == set()
    assert cores(w, M.minimal_rule_ablation_core_cuts(w, range(w.n))) == [
        ["A", "C"],
        ["A", "D"],
        ["B", "C"],
        ["B", "D"],
    ]
    fn = lambda s: (s[0] == 1 and s[1] == 1) or (s[2] == 1 and s[3] == 1)
    cuts = M.minimal_state_ablation_cuts(w, (1, 1, 1, 1), fn)
    assert cores(w, cuts) == [["A", "B", "C", "D"]]
    rep = M.repair_analysis(w, [s for s in w.states if fn(s)], range(w.n))
    assert rep["ok"] is True and rep["worst_cost"] == 1


def test_selfguard_refresh_only_exact():
    w = W.build_selfguard_refresh_only()
    rc = M.minimal_cores(w, M.regenerative_closure, range(w.n))
    assert cores(w, rc) == [["A", "B"]]
    assert cores(w, M.minimal_cores(w, M.type_closure, range(w.n))) == [["A", "B"]]
    K = frozenset({0, 1, 2})
    assert M.type_closure(w, K) is True
    assert M.regenerative_closure(w, K) is False
    assert M.guarded_local(w, K) is True
    assert M.one_shot_repair_core(w, K)["ok"] is False
    fn = lambda s: s[0] == 1 and s[1] == 1 and s[2] in (1, 2)
    rep = M.repair_analysis(w, [s for s in w.states if fn(s)], range(w.n))
    assert rep["ok"] is False
    assert rep["first_failure"]["damage_site_name"] == "C"
    cuts = M.minimal_state_ablation_cuts(w, (1, 1, 1), fn)
    assert cores(w, cuts) == [["C"], ["A", "B"]]
    assert cores(w, M.minimal_rule_ablation_core_cuts(w, range(w.n))) == [["A"], ["B"]]
    assert cores(
        w, M.minimal_cores(M.rule_ablation(w, {2}), M.regenerative_closure, range(w.n))
    ) == [["A", "B"]]


def test_unguarded_toggle_static_exact():
    u = W.build_unguarded_setter()
    assert cores(u, M.minimal_cores(u, M.regenerative_closure, range(u.n))) == [
        ["A"],
        ["B"],
    ]
    assert cores(
        u,
        M.minimal_cores(
            u,
            lambda ww, K: M.regenerative_closure(ww, K) and M.guarded_local(ww, K),
            range(u.n),
        ),
    ) == []
    for K in (frozenset({0}), frozenset({1})):
        assert M.one_shot_repair_core(u, K)["ok"]
        assert M.d_closure_analysis(u, K)["closed"] is True
    fn = lambda s: s[0] == 1 and s[1] == 1
    assert M.minimal_state_ablation_cuts(u, (1, 1), fn) == []
    assert any(fn(s) for s in u.reachable_from((0, 0)))
    assert cores(u, M.minimal_rule_ablation_core_cuts(u, range(u.n))) == [["A", "B"]]

    t = W.build_toggle_noise()
    assert cores(t, M.minimal_cores(t, M.regenerative_closure, range(t.n))) == [
        ["N0"],
        ["N1"],
    ]
    assert cores(
        t,
        M.minimal_cores(
            t,
            lambda ww, K: M.regenerative_closure(ww, K) and M.guarded_local(ww, K),
            range(t.n),
        ),
    ) == []
    fn2 = lambda s: s[0] == 1 and s[1] == 1
    assert M.repair_analysis(t, [s for s in t.states if fn2(s)], range(t.n))["ok"]
    assert M.d_closure_analysis(t, frozenset({0}))["closed"] is True
    assert M.minimal_state_ablation_cuts(t, (1, 1), fn2) == []

    s = W.build_static_identity()
    assert cores(s, M.minimal_cores(s, M.type_closure, range(s.n))) == [["A"]]
    assert cores(s, M.minimal_cores(s, M.regenerative_closure, range(s.n))) == []
    assert M.one_shot_repair_core(s, frozenset({0}))["ok"] is False
    assert [e.name for e, _ in s.enabled_events(s.x0)] == ["renew_A"]
    assert s.successors(s.x0) == frozenset()
    assert s.reachable_from(s.x0) == frozenset({(1,)})


def test_extension_gateway_and_maintenance_separation():
    m = W.build_mutual_two_role_extension()
    assert cores(m, M.minimal_cores(m, M.regenerative_closure, range(m.n))) == [
        ["A", "B"]
    ]
    g = M.gateway_analysis(m, frozenset({0, 1}), 2)
    assert g["gateway"] is True and g["intact_reachable"] and not g["reachable_with_K_ablated"]

    e = W.build_extension_only()
    assert cores(e, M.minimal_cores(e, M.regenerative_closure, range(e.n))) == []
    assert M.one_shot_repair_core(e, frozenset({0}))["ok"] is False
    g2 = M.gateway_analysis(e, frozenset({0}), 1)
    assert g2["gateway"] is True
    assert not any(s[1] == 1 for s in e.reachable_from((0, 0)))
    assert any(s[1] == 1 for s in e.reachable_from(e.x0))

    n = W.build_toggle_noise()
    gn = M.gateway_analysis(n, frozenset({0}), 1)
    assert gn["gateway"] is False and gn["reachable_with_K_ablated"] is True


def test_exhaustive_guarded_family_counts():
    ex = EX.run_exhaustive((2, 3))
    c2, c3 = ex["2"], ex["3"]
    assert c2["worlds"] == 64 and c3["worlds"] == 4096
    assert c2["guarded_empty_worlds"] == 16
    assert c3["guarded_empty_worlds"] == 512
    assert c2["P1_violations"] == 0 and c3["P1_violations"] == 0
    assert c2["P2_violations"] == 0 and c3["P2_violations"] == 0
    assert c2["P3_guarded_attr_cases"] == 48
    assert c3["P3_guarded_attr_cases"] == 3584
    assert c2["P3_guarded_dclosure_closed"] == 0
    assert c3["P3_guarded_dclosure_closed"] == 0
    assert c2["guarded_all_inactive_in_attr"] == 0
    assert c3["guarded_all_inactive_in_attr"] == 0
    assert c2["P3_unguarded_dclosure_closed_cases"] == 104
    assert c3["P3_unguarded_dclosure_closed_cases"] == 17216


def test_results_json_matches_build():
    path = HERE / "data" / "d2_results.json"
    assert path.exists(), "run d2_study.py first"
    loaded = json.loads(path.read_text(encoding="utf-8"))
    rebuilt = json.loads(json.dumps(S.build_results(), sort_keys=True))
    assert loaded == rebuilt
