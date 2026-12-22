"""Tests for Experiment C: observing and controlling a region.

All assertions are exact GF(2), integer, or exact finite enumeration checks,
except Shannon entropy values, which are floats from exact class-size counts.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.observability.cut_profiles import (
    graph_cut_profile_general,
    rational_rank_int,
    tripartite_cut_profile_general,
)
from experiments.observability.gf2 import (
    in_span,
    mat_mul,
    mat_pow,
    mat_vec,
    nullspace,
    parity,
    rank,
    rowspace_basis,
    transpose_rows,
    xor_selected,
)
from experiments.observability.invariants import (
    g_tripartite,
    party_cut_profile,
    scaled_cut_certificate,
    tripartite_cut_profiles,
)
from experiments.observability.linear import (
    LINEAR_RULES,
    ca_matrix,
    check_all_sets_augmentation,
    check_grouped_submodularity,
    check_matroid_exchange,
    exact_grouped_cover,
    exchange_failure_witness,
    force_output_open_loop,
    greedy_grouped_cover,
    greedy_witness_dim4,
    greedy_witness_dim6_strict,
    grouped_sensor_analysis,
    linear_coefficients,
    observability_matrix,
    observability_traces,
    reachability_traces,
    row_orbit,
    trace_subspaces,
)
from experiments.observability.nonlinear import (
    adaptive_force_output,
    apply_rule,
    controlled_trace,
    min_individual_observations_nonlinear,
    min_interventions_identify_adaptive,
    min_interventions_identify_open_loop,
    open_loop_force_output,
    passive_classes,
    passive_sensor_search,
    passive_trace,
    simulate_adaptive_policy,
    transition_table,
)
from experiments.observability.subspace_minimality import (
    exhaustive_three_location_analysis,
)


def test_gf2_core():
    rows = [0b101, 0b011, 0b110]
    assert rank(rows) == 2
    ns = nullspace(rows, 3)
    assert len(ns) == 1
    for x in ns:
        for r in rows:
            assert parity(r & x) == 0
    assert transpose_rows(transpose_rows(rows)) == rows
    assert mat_mul(rows, rows) == [3, 6, 5]
    assert mat_vec(rows, 0b001) == 3
    assert mat_pow(rows, 0) == [1, 2, 4]
    assert mat_pow(rows, 2) == mat_mul(rows, rows)
    assert xor_selected(rows, 0b011) == rows[0] ^ rows[1]
    assert rational_rank_int([[1, 1], [1, 1]]) == 1
    assert rational_rank_int([[1, 1], [1, 0]]) == 2
    assert in_span(0b111, ns) is True


def test_linear_rules_and_ca_matrix_conventions():
    assert LINEAR_RULES == (0, 60, 90, 102, 150, 170, 204, 240)
    assert linear_coefficients(30) is None
    assert linear_coefficients(110) is None
    for rule in (90, 102, 170):
        assert linear_coefficients(rule) is not None
        a = ca_matrix(rule, 3)
        for x in range(8):
            assert apply_rule(rule, 3, x) == mat_vec(a, x)
    # Rule 90 on the three-cell ring: y_i = x_{i-1} XOR x_{i+1}.
    a90 = ca_matrix(90, 3)
    assert a90 == [0b110, 0b101, 0b011]
    # Rule 102: y_i = x_i XOR x_{i+1}.
    assert ca_matrix(102, 3) == [0b011, 0b110, 0b101]
    # Rule 170: y_i = x_{i+1}.
    assert ca_matrix(170, 3) == [0b010, 0b100, 0b001]


def test_observability_rows_and_grouped_cover_small():
    a = ca_matrix(90, 3)
    c = [1, 2, 4]
    traces = observability_traces(a, c, 2)
    assert traces[0] == row_orbit(1, a, 2)
    assert observability_matrix(a, c, 2) == [r for t in traces for r in t]
    an = grouped_sensor_analysis(a, c, 2)
    assert an["observable_dim"] == 3 and an["fully_observable"] is True
    assert an["trace_dims"] == [2, 2, 2]
    assert an["individual"]["min_individual_observations"] == 3
    assert an["exact_grouped"]["cost"] == 2
    assert sorted(an["exact_grouped"]["optimal_subsets"]) == [
        [0, 1],
        [0, 2],
        [1, 2],
    ]
    assert an["greedy_grouped"]["chosen"] == [0, 1]
    assert an["greedy_grouped"]["cost"] == 2
    assert an["greedy_suboptimal"] is False

    a102 = ca_matrix(102, 3)
    an102 = grouped_sensor_analysis(a102, c, 2)
    assert an102["trace_dims"] == [3, 3, 3]
    assert an102["exact_grouped"]["cost"] == 1
    assert an102["exact_grouped"]["optimal_subsets"] == [[0], [1], [2]]
    # All linear CA rules with C=I and T=2 are fully observable; individual
    # observations always cost n=3, while grouped exact cost differs.
    expected_grouped = {0: 3, 60: 1, 90: 2, 102: 1, 150: 2, 170: 1, 204: 3, 240: 1}
    for rule in LINEAR_RULES:
        an = grouped_sensor_analysis(ca_matrix(rule, 3), c, 2)
        assert an["observable_dim"] == 3
        assert an["individual"]["min_individual_observations"] == 3
        assert an["exact_grouped"]["cost"] == expected_grouped[rule]
        assert an["greedy_grouped"]["cost"] == expected_grouped[rule]


def test_linear_output_entropy_equals_observability_rank():
    import math

    for rule in LINEAR_RULES:
        a = ca_matrix(rule, 3)
        traces = observability_traces(a, [1, 2, 4], 2)
        for sm in range(1, 8):
            rows = [
                v
                for loc in range(3)
                if (sm >> loc) & 1
                for v in traces[loc]
            ]
            r = rank(rows)
            pc = passive_classes(rule, 3, 2, sm)
            assert pc["num_classes"] == 1 << r
            assert math.isclose(pc["entropy_bits"], r, abs_tol=1e-12)


def test_reachability_columns_and_transpose_duality():
    for n in (3, 4):
        b_cols = [1 << i for i in range(n)]
        for rule in LINEAR_RULES:
            a = ca_matrix(rule, n)
            r_traces = reachability_traces(a, b_cols, n - 1)
            # Transpose of reachability columns are observability rows of A^T.
            a_t = transpose_rows(a)
            o_traces = observability_traces(a_t, [1 << i for i in range(n)], n - 1)
            for r_loc, o_loc in zip(r_traces, o_traces):
                # A column vector v and its transpose have the same bitmask,
                # and e_i^T (A^T)^j = ((A^j) e_i)^T.
                assert rowspace_basis(r_loc) == rowspace_basis(o_loc)
    # Explicit rule reflection in transposed dynamics.
    assert transpose_rows(ca_matrix(102, 4)) == ca_matrix(60, 4)
    assert transpose_rows(ca_matrix(170, 4)) == ca_matrix(240, 4)
    assert transpose_rows(ca_matrix(90, 4)) == ca_matrix(90, 4)
    assert transpose_rows(ca_matrix(150, 4)) == ca_matrix(150, 4)
    # Reachability grouped cover matches observability of transposed rule.
    for n in (3, 4):
        b_cols = [1 << i for i in range(n)]
        for rule in LINEAR_RULES:
            a = ca_matrix(rule, n)
            r_bases = trace_subspaces(reachability_traces(a, b_cols, n - 1))
            r_dim = rank([v for b in r_bases for v in b])
            r_exact = exact_grouped_cover(
                reachability_traces(a, b_cols, n - 1), target_dim=r_dim
            )["cost"]
            a_t = transpose_rows(a)
            an_t = grouped_sensor_analysis(
                a_t, [1 << i for i in range(n)], n - 1
            )
            assert r_dim == an_t["observable_dim"]
            assert r_exact == an_t["exact_grouped"]["cost"]
            assert r_exact == greedy_grouped_cover(
                r_bases, target_dim=r_dim
            )["cost"]


def test_individual_observations_matroid_vs_grouped_exchange_failure():
    rows = [0b011, 0b110, 0b101, 0b111]
    assert check_matroid_exchange(rows) is True
    ex = exchange_failure_witness()
    assert ex["traces"] == [[1, 2], [1], [2]]
    assert ex["singleton_ranks"] == [2, 1, 1]
    assert ex["all_sets_augmentation_holds"] is False
    assert ex["submodular"] is True
    assert check_grouped_submodularity(ex["traces"]) is True
    assert check_all_sets_augmentation(ex["traces"]) is False


def test_greedy_witness_dim4_tie_sensitive():
    w = greedy_witness_dim4()
    an = w["analysis"]
    assert an["trace_dims"] == [2, 2, 2]
    assert an["observable_dim"] == 4
    assert an["exact_grouped"]["cost"] == 2
    assert an["exact_grouped"]["optimal_subsets"] == [[1, 2]]
    assert an["greedy_grouped"]["cost"] == 3
    assert an["greedy_grouped"]["chosen"] == [0, 1, 2]
    assert an["greedy_suboptimal"] is True
    assert an["individual"]["min_individual_observations"] == 4
    # Check the intended trace subspaces span(e0,e2), span(e0,e1), span(e2,e3).
    a = w["a_rows"]
    c = w["c_rows"]
    orbits = [rowspace_basis(row_orbit(ci, a, 1)) for ci in c]
    assert orbits[0] == rowspace_basis([0b0101, 0b0100])
    assert orbits[1] == rowspace_basis([0b0010, 0b0001])
    assert orbits[2] == rowspace_basis([0b1000, 0b0100])


def test_greedy_witness_dim6_strict():
    w = greedy_witness_dim6_strict()
    an = w["analysis"]
    assert an["trace_dims"] == [4, 3, 3]
    assert an["observable_dim"] == 6
    assert an["exact_grouped"]["cost"] == 2
    assert an["exact_grouped"]["optimal_subsets"] == [[1, 2]]
    assert an["greedy_grouped"]["cost"] == 3
    assert an["greedy_grouped"]["chosen"] == [0, 1, 2]
    assert an["greedy_suboptimal"] is True
    assert an["individual"]["min_individual_observations"] == 6
    a = w["a_rows"]
    c = w["c_rows"]
    orbits = [rowspace_basis(row_orbit(ci, a, 3)) for ci in c]
    assert orbits[0] == rowspace_basis([1, 2, 8, 16])
    assert orbits[1] == rowspace_basis([1, 2, 4])
    assert orbits[2] == rowspace_basis([8, 16, 32])
    # Strict first-pick margin: loc0 has larger rank than both others, and
    # after loc0 either other trace leaves rank 5 < 6.
    assert an["trace_dims"][0] > max(an["trace_dims"][1:])
    assert rank(orbits[0] + orbits[1]) == 5
    assert rank(orbits[0] + orbits[2]) == 5


def test_sensor_library_dependence_same_dynamics():
    # Same dynamics A, same number of sensor locations (3), all fully
    # observable with entropy/individual cost 4, but exact grouped cost 2 vs 3.
    a_rows = [2, 14, 12, 12]
    c1 = [11, 14, 13]
    c2 = [15, 8, 2]
    an1 = grouped_sensor_analysis(a_rows, c1, 2)
    an2 = grouped_sensor_analysis(a_rows, c2, 2)
    for an in (an1, an2):
        assert an["observable_dim"] == 4
        assert an["fully_observable"] is True
        assert an["individual"]["min_individual_observations"] == 4
        assert an["num_locations"] == 3
    assert an1["trace_dims"] == [1, 1, 3]
    assert an1["exact_grouped"]["cost"] == 2
    assert an1["exact_grouped"]["optimal_subsets"] == [[0, 2]]
    assert an2["trace_dims"] == [2, 2, 2]
    assert an2["exact_grouped"]["cost"] == 3
    assert an2["exact_grouped"]["optimal_subsets"] == [[0, 1, 2]]


def test_exhaustive_subspace_minimality_for_three_locations():
    n3 = exhaustive_three_location_analysis(3)
    assert n3["num_subspaces"] == 16
    assert n3["ordered_triples"] == 4096
    assert n3["greedy_failures"] == 0
    assert n3["strict_first_pick_failures"] == 0
    n4 = exhaustive_three_location_analysis(4)
    assert n4["num_subspaces"] == 67
    assert n4["ordered_triples"] == 300763
    assert n4["greedy_failures"] == 5040
    assert n4["strict_first_pick_failures"] == 0
    assert n4["example"]["dims"] == [2, 2, 2]
    assert n4["example"]["exact"] == 2 and n4["example"]["greedy"] == 3


def test_calibration_cut_profiles_and_g_exact():
    blocks = [[0], [1], [2]]
    expected_g = {90: (2, 0), 102: (0, 1), 170: (0, 1), 150: (2, 0)}
    for rule in (90, 102, 170, 150):
        a = ca_matrix(rule, 3)
        g = g_tripartite(a, 3, blocks)
        assert g["s_schmidt"] == [2, 2, 2]
        gv, ev = expected_g[rule]
        assert g["g"] == gv
        assert g["e"] == {"e_AB": ev, "e_BC": ev, "e_CA": ev}
        profs = tripartite_cut_profiles(a, 3, blocks)
        for p in profs:
            assert p["flat_certified"] is True
            assert p["log2_rank"] == 2
            assert p["normalized_squared_singular_value"] == 0.25
            assert p["multiplicity"] == 4
        gen = tripartite_cut_profile_general(rule, 3, blocks, 1)
        assert gen["log2_ranks"] == [2, 2, 2]
        assert gen["flat_flags"] == [True, True, True]
        # Rule 90 and 102 have identical party cut spectra.
    # Degenerate rules: party cuts are product (rank 1, normalized squared 1).
    for rule in (0, 204):
        a = ca_matrix(rule, 3)
        g = g_tripartite(a, 3, blocks)
        assert g["g"] == 0 and g["s_schmidt"] == [0, 0, 0]
        p = party_cut_profile(a, 3, [0])
        assert p["flattening_rank"] == 1
        assert p["flat_certified"] is True
        assert p["normalized_squared_singular_value"] == 1.0
    # Scaled t=2, N=6 checks.
    for rule in (90, 102):
        cert = scaled_cut_certificate(rule, 2)
        assert cert["n"] == 6
        for p in cert["party_profiles"]:
            assert p["flat_certified"] is True
            assert p["log2_rank"] == 4
            assert p["normalized_squared_singular_value"] == 1 / 16
            assert p["multiplicity"] == 16
        f_rows = mat_pow(ca_matrix(rule, 6), 2)
        g = g_tripartite(f_rows, 6, [[0, 1], [2, 3], [4, 5]])
        assert g["s_schmidt"] == [4, 4, 4]
        if rule == 90:
            assert g["g"] == 4
            assert g["e"] == {"e_AB": 0, "e_BC": 0, "e_CA": 0}
        else:
            assert g["g"] == 0
            assert g["e"] == {"e_AB": 2, "e_BC": 2, "e_CA": 2}


def test_nonlinear_cut_profile_flatness_certificates():
    blocks = [[0], [1], [2]]
    flat_cut = tripartite_cut_profile_general(30, 3, blocks, 1)
    assert flat_cut["log2_ranks"] == [2, 2, 2]
    assert flat_cut["flat_flags"] == [True, True, True]
    assert [p["normalized_squared_singular_value"] for p in flat_cut["profiles"]] == [
        0.25,
        0.25,
        0.25,
    ]
    nonflat = tripartite_cut_profile_general(5, 3, blocks, 1)
    assert nonflat["log2_ranks"] == [2, 2, 2]
    assert nonflat["flat_flags"] == [False, False, False]
    # Exact Gram certificate is integer; trace equals tensor entry count 2^n.
    p = graph_cut_profile_general(5, 3, [0], 1)
    assert sum(p["gram"][i][i] for i in range(p["num_rows"])) == 8


def test_nonlinear_rule15_vs_rule30_static_profile_insufficiency():
    # Both rules are nonlinear and have identical exact party cut profiles,
    # identical full-trace entropy 3 bits, and individual cost 3, yet different
    # optimal grouped sensor costs.
    for rule in (15, 30):
        assert linear_coefficients(rule) is None
        cp = tripartite_cut_profile_general(rule, 3, [[0], [1], [2]], 1)
        assert cp["log2_ranks"] == [2, 2, 2]
        assert cp["flat_flags"] == [True, True, True]
        assert [
            p["normalized_squared_singular_value"] for p in cp["profiles"]
        ] == [0.25, 0.25, 0.25]
        ps = passive_sensor_search(rule, 3, 2)
        assert ps["full_sensor_entropy_bits"] == 3.0
        assert min_individual_observations_nonlinear(rule, 3, 2)[
            "min_individual_observations"
        ] == 3
    ps15 = passive_sensor_search(15, 3, 2)
    ps30 = passive_sensor_search(30, 3, 2)
    assert ps15["exact_min_sensors"] == 1
    assert ps15["optimal_sensor_sets"] == [1, 2, 4]
    assert ps30["exact_min_sensors"] == 2
    assert ps30["optimal_sensor_sets"] == [3, 5, 6]
    for ps in (ps15, ps30):
        assert ps["greedy_entropy"]["suboptimal"] is False
        assert ps["greedy_classes"]["suboptimal"] is False
        assert ps["greedy_pairs"]["suboptimal"] is False


def test_active_probing_rule29_witness():
    rule, n, t = 29, 3, 2
    assert linear_coefficients(rule) is None
    assert len(set(transition_table(rule, n))) == 8  # bijective on ring 3
    ps = passive_sensor_search(rule, n, t)
    assert ps["exact_min_sensors"] == 3
    assert ps["optimal_sensor_sets"] == [7]
    pc = passive_classes(rule, n, t, 1)
    assert pc["num_classes"] == 4
    assert pc["entropy_bits"] == 2.0
    assert pc["classes"] == [[0, 4], [1, 3], [2, 6], [5, 7]]
    assert pc["identifies_initial_state"] is False

    ol = min_interventions_identify_open_loop(rule, n, t, 1)
    assert ol["possible"] is True
    assert ol["min_interventions"] == 1
    assert ol["example_control"] == [1, 0]
    ft = transition_table(rule, n)
    sigs = [
        controlled_trace(rule, n, t, (1, 0), 1, x, ft) for x in range(8)
    ]
    assert len(set(sigs)) == 8
    # Explicit ambiguity split: states 1 and 3 collide passively, separate actively.
    assert passive_trace(rule, n, t, 1, 1, ft) == passive_trace(
        rule, n, t, 1, 3, ft
    )
    assert sigs[1] != sigs[3]
    assert passive_trace(rule, n, t, 1, 1, ft) == (1, 1, 1)
    assert sigs[1] == (1, 0, 0) and sigs[3] == (1, 0, 1)
    # No sensors => probing cannot identify.
    assert min_interventions_identify_open_loop(rule, n, t, 0)["possible"] is False
    # Adaptive does not improve on open-loop here (one intervention is optimal).
    ad = min_interventions_identify_adaptive(rule, n, t, 1)
    assert ad["possible"] is True and ad["min_interventions"] == 1
    # Individual observations still cost n=3 by counting/observing time 0.
    assert min_individual_observations_nonlinear(rule, n, t)[
        "min_individual_observations"
    ] == 3


def test_linear_rules_active_probing_cannot_change_identifiability():
    # For linear F(x)=Ax and additive control x'=Ax+u, control adds a known
    # offset to every observation, so injectivity of the sensor map is
    # independent of the control sequence.
    for rule in LINEAR_RULES:
        for sm in range(1, 8):
            pc = passive_classes(rule, 3, 2, sm)
            ol = min_interventions_identify_open_loop(rule, 3, 2, sm)
            ad = min_interventions_identify_adaptive(rule, 3, 2, sm)
            if pc["identifies_initial_state"]:
                assert ol["possible"] is True
                assert ol["min_interventions"] == 0
                assert ad["min_interventions"] == 0
            else:
                assert ol["possible"] is False
                assert ad["possible"] is False


def test_individual_observation_counting_bound():
    for rule in (0, 15, 29, 30, 110, 204):
        res = min_individual_observations_nonlinear(rule, 3, 2)
        assert res["min_individual_observations"] == 3
        assert res["example_points"] == [(0, 0), (0, 1), (0, 2)]
    res4 = min_individual_observations_nonlinear(30, 4, 2)
    assert res4["min_individual_observations"] == 4


def test_linear_open_loop_forcing_matches_nonlinear_enumerator():
    for rule in LINEAR_RULES:
        a = ca_matrix(rule, 3)
        b_cols = [1, 2, 4]
        for target in (0, 1):
            for desired in (0, 1):
                lin = force_output_open_loop(
                    a, b_cols, 1 << target, 2, desired, uncertainty_basis=None
                )
                nl = open_loop_force_output(rule, 3, 2, target, desired)
                assert lin["possible"] == nl["possible"]
                assert lin["min_interventions"] == nl["min_interventions"]
    # Concrete cases from the reachability criterion.
    # Rule 0: A=0, so x_T=u_{T-1}; desired 0 costs 0, desired 1 costs 1.
    a0 = ca_matrix(0, 3)
    assert force_output_open_loop(a0, [1, 2, 4], 1, 2, 0)["min_interventions"] == 0
    assert force_output_open_loop(a0, [1, 2, 4], 1, 2, 1)["min_interventions"] == 1
    # Rule 204 identity: c A^T = c != 0, so unknown initial bit cannot be
    # canceled open-loop; Rule 170 shift likewise.
    for rule in (204, 170, 90):
        a = ca_matrix(rule, 3)
        assert force_output_open_loop(a, [1, 2, 4], 1, 2, 1)["possible"] is False


def test_adaptive_forcing_rule9_and_rule30():
    # Rule 9: open-loop forcing costs 3 interventions; feedback with full
    # sensors costs 1.  Explicit sequences/policies are verified by simulation.
    rule = 9
    ol = open_loop_force_output(rule, 3, 2, 0, 1)
    assert ol["possible"] is True
    assert ol["min_interventions"] == 3
    assert ol["example_control"] == [5, 1]
    ft = transition_table(rule, 3)
    for x0 in range(8):
        x = x0
        for t in range(2):
            x = ft[x] ^ ol["example_control"][t]
        assert (x & 1) == 1
    af = adaptive_force_output(rule, 3, 2, 0, 1, sensor_mask=7, build_policy=True)
    assert af["possible"] is True and af["min_interventions"] == 1
    sim = simulate_adaptive_policy(rule, 3, 2, 0, 1, 7, af["policy"])
    assert sim["verified"] is True
    assert sim["max_interventions_on_paths"] == 1
    # With no sensors, adaptive forcing equals open-loop optimal cost.
    af0 = adaptive_force_output(rule, 3, 2, 0, 1, sensor_mask=0)
    assert af0["possible"] is True and af0["min_interventions"] == 3

    # Rule 30: no open-loop sequence forces cell 0 to 1 at T=2 from all states,
    # but feedback with sensors on cells {0,1} (mask 3) does so with 1
    # intervention.
    rule = 30
    ol30 = open_loop_force_output(rule, 3, 2, 0, 1)
    assert ol30["possible"] is False
    assert adaptive_force_output(rule, 3, 2, 0, 1, sensor_mask=0)["possible"] is False
    af30 = adaptive_force_output(rule, 3, 2, 0, 1, sensor_mask=3, build_policy=True)
    assert af30["possible"] is True and af30["min_interventions"] == 1
    sim30 = simulate_adaptive_policy(rule, 3, 2, 0, 1, 3, af30["policy"])
    assert sim30["verified"] is True
    assert sim30["max_interventions_on_paths"] == 1
    # A single cell sensor (cell 2, mask 4) needs 2 interventions; masks
    # 3,5,6,7 need 1; masks 0,1,2 are impossible.
    costs = {
        sm: adaptive_force_output(rule, 3, 2, 0, 1, sensor_mask=sm)[
            "min_interventions"
        ]
        for sm in range(8)
    }
    assert costs == {0: None, 1: None, 2: None, 3: 1, 4: 2, 5: 1, 6: 1, 7: 1}


def test_nonlinear_passive_greedy_scan_small():
    from collections import defaultdict

    for n, expected_dist, expected_greedy_failures in (
        (3, {1: 14, 2: 100, 3: 142}, 0),
        (4, {2: 52, 3: 42, 4: 162}, 0),
    ):
        dist = defaultdict(int)
        failures = 0
        for rule in range(256):
            res = passive_sensor_search(rule, n, 2)
            dist[res["exact_min_sensors"]] += 1
            for key in ("greedy_entropy", "greedy_classes", "greedy_pairs"):
                if res[key]["suboptimal"]:
                    failures += 1
        assert dict(dist) == expected_dist
        assert failures == expected_greedy_failures
