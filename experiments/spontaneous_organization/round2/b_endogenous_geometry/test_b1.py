"""Contract tests for B1 fixed vs adaptively maintained connectivity."""

from fractions import Fraction
import itertools
import json
import os

import pytest

import b1_core as core
import b1_worlds as wm
import b1_study as study

HERE = os.path.dirname(os.path.abspath(__file__))


def load_results():
    with open(os.path.join(HERE, "b1_results.json"), encoding="utf-8") as f:
        return json.load(f)


def test_one_site_write_event_family():
    """Every event writes exactly one site or link register (Hamming diff 1)."""
    w = wm.worlds()["A"]
    costs = wm.COST_VECTORS["high_nucleation"]
    seen = core.reachable_states(w, costs, 0, constructive_only=False)
    assert seen
    for s in seen:
        for _name, _kind, nxt in core.enabled_events(s, w, costs):
            assert core.popcount(s ^ nxt) == 1
    # damage and break are separate one-site events, not multi-write bundles
    names = [n for n, _k, _t in core.enabled_events(0, w, costs)]
    assert all(n.startswith("nuc") for n in names)


def test_initial_state_rootless_and_no_supplied_structure():
    worlds = wm.worlds()
    assert core.is_org_common(0, 0) is False
    w = worlds["A"]
    assert w.rootless() and core.automorphisms(w.allowed_links) == core.all_site_permutations()
    # rootless fixed topologies and non-rootless controls
    assert worlds["F_C4"].rootless() and worlds["F_K4_strict"].rootless()
    assert worlds["F_2K2"].rootless()
    assert not worlds["F_star0"].rootless() and not worlds["F_path0"].rootless()
    # every O_common state has all sites active and at least 3 links
    min_links = min(core.popcount(x) for x in range(1 << core.N_PAIRS)
                    if core.is_org_common((1 << core.N) - 1, x))
    assert min_links == 3


def test_rootless_fixed_cap3_allowed_vs_active_boundary():
    rootless_reaching = []
    nonrootless_reaching = []
    for x in range(1 << core.N_PAIRS):
        T = frozenset(k for k in core.ALL_LINKS if (x >> k) & 1)
        can = any(core.is_org_common((1 << core.N) - 1, core.bits_of(sub))
                  for r in range(len(T) + 1)
                  for sub in itertools.combinations(T, r))
        if can and core.is_vertex_transitive(T):
            rootless_reaching.append(sorted(T))
        if can and not core.is_vertex_transitive(T):
            nonrootless_reaching.append(sorted(T))
    # three labeled 4-cycles plus K4; two isomorphism classes
    assert len(rootless_reaching) == 4
    assert min(len(t) for t in rootless_reaching) == 4
    assert min(len(t) for t in nonrootless_reaching) == 3
    cap3 = wm.cap_worlds(3)
    c = wm.COST_VECTORS["high_nucleation"]
    assert "F_K4_common_cap3" in cap3
    assert study.formula_accessibility(cap3["A_cap3"], c) == 16
    assert study.formula_accessibility(cap3["F_K4_common_cap3"], c) == 16
    # rootless fixed F_K4_common under active cap 3 matches A_cap3 exactly
    d, word = core.dijkstra(cap3["F_K4_common_cap3"], c, 0, cap3["F_K4_common_cap3"].is_org)
    assert d == 16 and word is not None
    for sc, costs in wm.COST_VECTORS.items():
        assert (study.formula_accessibility(cap3["F_K4_common_cap3"], costs)
                == study.formula_accessibility(cap3["A_cap3"], costs))
    assert study.min_links_for_target(cap3["F_K4_common_cap3"]) == 3
    assert study.min_links_for_target(cap3["F_C4_cap3"]) is None
    assert study.formula_accessibility(cap3["F_C4_cap3"], c) is None
    assert study.formula_accessibility(cap3["F_K4_strict_cap3"], c) is None
    assert study.formula_accessibility(cap3["F_star0_cap3"], c) == 16
    # active cap <=2 cannot realize O_common (minimum 3 active links)
    A_cap2 = core.World("A_cap2", core.complete_links(), fixed_links=None,
                        target="common", max_active_links=2, adaptive=True)
    F_cap2 = core.World("F_K4_common_cap2", core.complete_links(), fixed_links=None,
                        target="common", max_active_links=2, adaptive=False)
    assert study.formula_accessibility(A_cap2, c) is None
    assert study.formula_accessibility(F_cap2, c) is None


def test_accessibility_formulas_exact():
    worlds = wm.worlds()
    for sc, costs in wm.COST_VECTORS.items():
        for name, w in worlds.items():
            d, word = core.dijkstra(w, costs, 0, w.is_org)
            assert d == study.formula_accessibility(w, costs), (sc, name)
            if d is not None:
                end, total, ok = study.replay(0, word, w, costs)
                assert ok and total == d and w.is_org(*core.unpack(end))
    c = wm.COST_VECTORS["high_nucleation"]
    assert study.formula_accessibility(worlds["A"], c) == 16
    assert study.formula_accessibility(worlds["F_C4"], c) == 17
    assert study.formula_accessibility(worlds["F_K4_strict"], c) == 19
    assert study.formula_accessibility(worlds["F_star0"], c) == 16
    assert study.formula_accessibility(worlds["F_path0"], c) is None
    assert study.formula_accessibility(worlds["F_2K2"], c) is None


def test_adaptive_diagonal_repair_beats_fixed_ring_from_same_ring_state():
    worlds = wm.worlds()
    c = wm.COST_VECTORS["high_nucleation"]
    ring_links = core.ring_links()
    st_ring = core.org_state_for_links(ring_links)
    pa = study.repair_profile(worlds["A"], st_ring, c)
    pf = study.repair_profile(worlds["F_C4"], st_ring, c)
    assert [r["repair_cost"] for r in pa["site_bursts"]] == [2, 2, 2, 2]
    assert [r["repair_cost"] for r in pf["site_bursts"]] == [3, 3, 3, 3]
    # exact witness uses a self-built diagonal to turn broken ring into star
    assert pa["site_bursts"][0]["repair_word"] == [["form02", 1], ["prop2->0", 1]]
    assert pa["site_bursts"][0]["repair_replay_ok"] is True
    assert pf["site_bursts"][0]["repair_replay_ok"] is True


def test_star_hub_worst_case_hurts_but_average_helps():
    worlds = wm.worlds()
    c = wm.COST_VECTORS["high_nucleation"]
    star = study.repair_profile(worlds["A"], core.org_state_for_links(core.star_links(0)), c)
    ring = study.repair_profile(worlds["F_C4"], core.canonical_fixed_state(worlds["F_C4"]), c)
    assert star["site_repair_max"] == 4 and ring["site_repair_max"] == 3
    assert star["site_repair_avg"] == study.frac(Fraction(5, 2))
    assert ring["site_repair_avg"] == study.frac(Fraction(3, 1))
    assert ring["site_repair_max"] <= 3 < star["site_repair_max"]


def test_round_cost_identity_and_crossover():
    org = [x for x in range(1 << core.N_PAIRS) if core.is_org_common((1 << core.N) - 1, x)]
    assert len(org) == 26
    assert all(core.popcount(x) + core.distance_sum(x) == 12 for x in org)
    star = core.bits_of(core.star_links(0))
    ring = core.bits_of(core.ring_links())
    # star - ring = cc - cm
    for cm, cc in [(1, 3), (3, 1), (2, 2), (1, 5), (5, 1)]:
        assert core.round_cost(star, cm, cc) - core.round_cost(ring, cm, cc) == cc - cm
    assert core.round_cost(star, 3, 1) == 18
    assert core.round_cost(ring, 3, 1) == 20
    assert core.round_cost(star, 1, 3) == 30
    assert core.round_cost(ring, 1, 3) == 28
    assert core.round_cost(star, 2, 2) == core.round_cost(ring, 2, 2) == 24


def test_link_break_tolerance_and_site_repair_no_scalar_order():
    worlds = wm.worlds()
    c = wm.COST_VECTORS["high_nucleation"]
    topo = core.canonical_adaptive_topologies()
    tri = study.repair_profile(worlds["A"], core.org_state_for_links(topo["tri_pendant4"]), c)
    ringA = study.repair_profile(worlds["A"], core.org_state_for_links(topo["ring4"]), c)
    k4m1 = study.repair_profile(worlds["A"], core.org_state_for_links(topo["k4_minus1"]), c)
    k4 = study.repair_profile(worlds["A"], core.org_state_for_links(topo["k4_full6"]), c)
    fals = study.repair_profile(worlds["F_C4"], core.canonical_fixed_state(worlds["F_C4"]), c)
    assert tri["link_breaks_tolerated_zero_cost"] == 1
    assert ringA["link_breaks_tolerated_zero_cost"] == 0
    assert fals["link_breaks_tolerated_zero_cost"] == 0
    assert k4m1["link_breaks_tolerated_zero_cost"] == 5
    assert k4["link_breaks_tolerated_zero_cost"] == 6
    # tri tolerates a link break but is worse on site repair average/max than ring4
    assert tri["site_repair_avg"] == study.frac(Fraction(9, 4))
    assert ringA["site_repair_avg"] == study.frac(Fraction(2, 1))
    assert tri["site_repair_max"] == 3 and ringA["site_repair_max"] == 2


def test_strict_fixed_vs_functional_predicate():
    worlds = wm.worlds()
    c = wm.COST_VECTORS["high_nucleation"]
    full = core.canonical_fixed_state(worlds["F_K4_strict"])
    strict = study.repair_profile(worlds["F_K4_strict"], full, c)
    common = study.repair_profile(worlds["F_K4_common"], full, c)
    assert strict["site_repair_max"] == 4 and common["site_repair_max"] == 2
    assert strict["link_breaks_tolerated_zero_cost"] == 0
    assert common["link_breaks_tolerated_zero_cost"] == 6


def test_lifetime_exact_equality_and_ordering():
    R = load_results()
    rows = R["lifetime"]["scenarios"]["high_nucleation"]["rows"]
    # A and F_K4_common have identical event systems
    for suffix in ("star3", "k4_full6"):
        a = rows[f"A::{suffix}"]["expected_steps"]
        b = rows[f"F_K4_common::{suffix}"]["expected_steps"]
        assert a["num"] * b["den"] == b["num"] * a["den"]
    star = Fraction(rows["A::star3"]["expected_steps"]["num"], rows["A::star3"]["expected_steps"]["den"])
    ring = Fraction(rows["A::ring4"]["expected_steps"]["num"], rows["A::ring4"]["expected_steps"]["den"])
    k4m1 = Fraction(rows["A::k4_minus1"]["expected_steps"]["num"], rows["A::k4_minus1"]["expected_steps"]["den"])
    k4 = Fraction(rows["A::k4_full6"]["expected_steps"]["num"], rows["A::k4_full6"]["expected_steps"]["den"])
    assert 0 < star < ring < k4m1 < k4
    fixed_ring = Fraction(rows["F_C4::ring4"]["expected_steps"]["num"], rows["F_C4::ring4"]["expected_steps"]["den"])
    assert fixed_ring < ring
    # CE2: non-rootless fixed star ties accessibility/repair but not lifetime
    fixed_star0 = Fraction(rows["F_star0::star3"]["expected_steps"]["num"],
                           rows["F_star0::star3"]["expected_steps"]["den"])
    assert fixed_star0 != star
    assert round(float(star), 4) == 2307.2046
    assert round(float(fixed_star0), 4) == 295.0425
    # orbit quotient equitability verified
    for info in R["lifetime"]["orbit_quotients"].values():
        assert info["equitable_verified_all_states"] is True


def test_symmetry_s4_and_relabeling():
    w = wm.worlds()["A"]
    costs = wm.COST_VECTORS["high_nucleation"]
    seen = sorted(core.reachable_states(w, costs, 0, constructive_only=False))[:40]
    perms = list(itertools.permutations(range(4)))
    for s in seen:
        evs = core.enabled_events(s, w, costs)
        for p in perms:
            ps = study.permute_state(s, p)
            mapped = sorted(core.canonical_state_id(*core.unpack(study.permute_state(nxt, p)), w.allowed_links)
                            for _n, _k, nxt in evs)
            got = sorted(core.canonical_state_id(*core.unpack(nxt), w.allowed_links)
                         for _n, _k, nxt in core.enabled_events(ps, w, costs))
            assert mapped == got
    # ring rotation preserves distance sum and repair multiset
    st = core.org_state_for_links(core.ring_links())
    p = (1, 2, 3, 0)
    pst = study.permute_state(st, p)
    assert core.distance_sum(core.unpack(st)[1]) == core.distance_sum(core.unpack(pst)[1])


def test_counterexamples_and_matched_budgets():
    R = load_results()
    ids = {c["id"] for c in R["counterexamples"]}
    assert len(ids) == 13
    assert "CE1_no_universal_adaptive_benefit" in ids
    assert "CE2_nonrootless_fixed_star_ties_accessibility_not_lifetime" in ids
    assert "CE10_rootless_fixed_cap3_boundary" in ids
    assert "CE13_adaptive_diagonal_helps_site_loss_repair_even_from_ring_state" in ids
    by_id = {c["id"]: c["witness"] for c in R["counterexamples"]}
    ce2 = by_id["CE2_nonrootless_fixed_star_ties_accessibility_not_lifetime"]
    assert ce2["accessibility_equal"] is True and ce2["repair_profile_equal"] is True
    assert ce2["lifetimes_equal"] is False
    assert round(ce2["adaptive_star_lifetime_steps_high_nucleation"], 4) == 2307.2046
    assert round(ce2["fixed_star0_lifetime_steps_high_nucleation"], 4) == 295.0425
    ce10 = by_id["CE10_rootless_fixed_cap3_boundary"]
    assert ce10["rootless_fixed_allowed_le3_reaches_O"] is False
    assert ce10["min_allowed_links_rootless_fixed"] == 4
    assert ce10["min_active_links_rootless_fixed"] == 3
    assert ce10["fixed_K4_common_cap3_reaches_O"] is True
    assert ce10["fixed_K4_common_cap3_cost_high_nucleation"] == 16
    assert ce10["adaptive_cap3_cost_high_nucleation"] == 16
    assert ce10["fixed_K4_common_cap3_equals_adaptive_cap3_cost"] is True
    assert ce10["fixed_C4_cap3_reaches_O"] is False
    assert ce10["fixed_K4_strict_cap3_reaches_O"] is False
    assert ce10["cap2_rootless_fixed_reaches_O"] is False
    assert ce10["cap2_adaptive_reaches_O"] is False
    for vals in ce10["cap3_costs_by_scenario"].values():
        assert vals["A_cap3"] == vals["F_K4_common_cap3"]
        assert vals["F_C4_cap3"] is None and vals["F_K4_strict_cap3"] is None
    mb = R["matched_budgets"]
    assert mb["link_registers_memory"] == 6
    assert mb["event_word_one_site_write"] is True
    assert R["worlds"]["A"]["rootless_vertex_transitive"] is True
    assert R["worlds"]["F_star0"]["rootless_vertex_transitive"] is False
    # all accessibility/repair word replays recorded OK
    for sc, dat in R["accessibility"].items():
        if sc == "reachable_counts":
            continue
        for row in dat["rows"].values():
            if row.get("word") is not None:
                assert row["word_replay_ok"] is True
    for key, prof in R["repair"]["profiles"].items():
        if prof.get("is_org"):
            assert all(x["repair_replay_ok"] for x in prof["site_bursts"] + prof["link_bursts"])
