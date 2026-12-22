import math
import os
import random
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from experiments.frames.frames import (
    enumerate_frames,
    frame_costs,
    frame_matrix,
    summarize_frames,
    translation_swap_count,
)
from experiments.frames.gf2 import (
    dependency_components,
    factorization_class,
    open_matrix_from_rule,
    rank_bits,
    reflect_rows,
    ring_matrix_from_rule,
    rule_linear_coefficients,
    shift_rows,
)
from experiments.frames.observer import (
    past_future_entropy,
    profile_entropy_multiset,
    profiles_permutation_equivalent,
    temporal_boundary_profile,
)
from experiments.frames.search import analyze_open_rule, analyze_ring_rule, certified_gaps
from experiments.frames.stabilizer import (
    LOCAL_CLIFFORDS,
    apply_local_clifford,
    general_stabilizer_profile,
    graph_code,
    normal_form_price_bounds,
    stabilizer_profile,
)
from experiments.frames import tensors

LOG2_7 = math.log2(7.0)


def _frame_rows_by_rs(rows):
    return {(row["r"], row["s"]): row for row in rows}


def test_rule_convention_and_t1_calibration():
    # Rule convention matches seed/context on all eight inputs.
    def bit(rule, l, c, h):
        return (rule >> (4 * l + 2 * c + h)) & 1

    for rule in (90, 102, 170):
        a, b, d, const = rule_linear_coefficients(rule)
        assert const == 0
        for l in (0, 1):
            for c in (0, 1):
                for h in (0, 1):
                    assert bit(rule, l, c, h) == (a * l) ^ (b * c) ^ (d * h)
    with pytest.raises(ValueError):
        rule_linear_coefficients(30)

    # Exact t=1 normal forms.
    p90 = stabilizer_profile(ring_matrix_from_rule(90, 3, 1), 1)
    p102 = stabilizer_profile(ring_matrix_from_rule(102, 3, 1), 1)
    p170 = stabilizer_profile(ring_matrix_from_rule(170, 3, 1), 1)
    assert p90 == {"g": 2, "e": (0, 0, 0), "s": (2, 2, 2)}
    assert p102 == {"g": 0, "e": (1, 1, 1), "s": (2, 2, 2)}
    assert p170 == {"g": 0, "e": (1, 1, 1), "s": (2, 2, 2)}

    # Exact integer tensor identities.
    assert tensors.rule102_to_rule170()
    assert tensors.rule90_hadamard_check() == {
        "parity_constant": True,
        "matches_4_ghz2": True,
    }
    strassen = tensors.strassen_rank7_check()
    assert strassen == {
        "strassen_matches_matmul": True,
        "rule170_matches_swapped_matmul": True,
        "num_terms": 7,
    }

    # Normalized party-cut spectra: rank 4 and four equal squared coeffs 1/4.
    for rule in (90, 102, 170):
        checks = tensors.flat_schmidt_check_t1(rule)
        for entry in checks:
            assert entry["rank"] == 4
            assert entry["ok_flat"] and entry["ok_norm"]
            assert entry["normalized_squared_value"] == "1/4"


def test_stabilizer_counts_match_general_L_and_local_clifford_invariance():
    for t in (1, 2):
        n = 3 * t
        for rule in (90, 102, 170):
            F = ring_matrix_from_rule(rule, n, t)
            optimized = stabilizer_profile(F, t)
            C, Cperp, total = graph_code(F, n)
            L = list(C) + [v << total for v in Cperp]
            parties = []
            for p in range(3):
                a = p * t
                b = a + t
                parties.append(
                    set(list(range(a, b)) + list(range(n + a, n + b)))
                )
            g, e, s = general_stabilizer_profile(L, parties, total)
            assert (g, e, s) == (optimized["g"], optimized["e"], optimized["s"])
            assert g >= 0 and all(x >= 0 for x in e) and all(x >= 0 for x in s)

    # Random local Cliffords (GL(2,2) per qubit) preserve g, e, s.
    rng = random.Random(2025)
    for rule in (90, 102, 170):
        F = ring_matrix_from_rule(rule, 3, 1)
        C, Cperp, total = graph_code(F, 3)
        L = list(C) + [v << total for v in Cperp]
        parties = [set([p, 3 + p]) for p in range(3)]
        base = general_stabilizer_profile(L, parties, total)
        for _ in range(4):
            transforms = [rng.choice(LOCAL_CLIFFORDS) for _ in range(total)]
            transformed = apply_local_clifford(L, total, transforms)
            assert general_stabilizer_profile(transformed, parties, total) == base


def test_scaled_power_of_two_frame_collapse():
    for t in (1, 2, 4, 8):
        n = 3 * t
        F90 = ring_matrix_from_rule(90, n, t)
        F102 = ring_matrix_from_rule(102, n, t)
        F170 = ring_matrix_from_rule(170, n, t)

        # Full maps differ by output translation by t.
        assert F90 == shift_rows(F102, t)

        p90 = stabilizer_profile(F90, t)
        p102 = stabilizer_profile(F102, t)
        p170 = stabilizer_profile(F170, t)
        assert p90 == {"g": 2 * t, "e": (0, 0, 0), "s": (2 * t, 2 * t, 2 * t)}
        assert p102 == {"g": 0, "e": (t, t, t), "s": (2 * t, 2 * t, 2 * t)}
        assert p170 == p102

        rows90 = enumerate_frames(F90, t)
        rows102 = enumerate_frames(F102, t)
        rows170 = enumerate_frames(F170, t)

        # The dihedral frame orbits of Rules 90 and 102 coincide.
        orbit90 = {
            (r["g"], r["e_AB"], r["e_BC"], r["e_CA"], r["s_A"], r["s_B"], r["s_C"])
            for r in rows90
        }
        orbit102 = {
            (r["g"], r["e_AB"], r["e_BC"], r["e_CA"], r["s_A"], r["s_B"], r["s_C"])
            for r in rows102
        }
        assert orbit90 == orbit102

        s90 = summarize_frames(rows90)
        s102 = summarize_frames(rows102)
        s170 = summarize_frames(rows170)
        assert s90["min_price_L"] == s102["min_price_L"] == 2 * t
        assert abs(s90["min_price_U"] - 2 * t) < 1e-12
        assert abs(s102["min_price_U"] - 2 * t) < 1e-12
        assert abs(s170["min_price_U"] - 0.0) < 1e-12
        assert s90["lab"]["price_U"] == pytest.approx(2 * t)
        assert s102["lab"]["price_U"] == pytest.approx(t * LOG2_7)
        assert s102["lab"]["price_L"] == pytest.approx(2 * t)

        # Fixed lab vs best moving charged costs at translation s=t.
        c = frame_costs(0, t, n, t)
        assert c["C_hop"] == 3 * t * t
        assert c["C_cut"] == 3 * t
        assert c["D_lb"] == t
        assert c["C_swap"] == 2 * t * t
        assert translation_swap_count(n, t) == 2 * t * t

        comps = dependency_components(F90, n)
        if t == 1:
            assert factorization_class(comps, n) == "connected"
        else:
            assert comps == ((6, t),)
            assert factorization_class(comps, n) == "triple_repeated"


def test_translation_swap_count_matches_bfs_small():
    from experiments.frames.frames import _translation_swap_count_bfs

    for n in (3, 4, 5, 6, 7, 8):
        bfs = _translation_swap_count_bfs(n)
        for s in range(n):
            assert bfs[(0, s)] == translation_swap_count(n, s)
        # reflection distances are nonnegative and bounded by BFS values
        for s in range(n):
            assert bfs[(1, s)] >= 0


def test_charged_comparison_t1_t2_t4():
    # t=1 exact values
    n = 3
    rows = {
        rule: enumerate_frames(ring_matrix_from_rule(rule, n, 1), 1)
        for rule in (90, 102, 170)
    }
    summaries = {rule: summarize_frames(r) for rule, r in rows.items()}
    by = {rule: _frame_rows_by_rs(r) for rule, r in rows.items()}

    assert summaries[90]["lab"]["price_U"] == pytest.approx(2.0)
    assert summaries[90]["lab"]["C_hop"] == 0
    assert summaries[102]["lab"]["price_U"] == pytest.approx(LOG2_7)
    assert summaries[102]["lab"]["price_L"] == pytest.approx(2.0)
    assert summaries[102]["best"]["price_U"] == pytest.approx(2.0)
    assert summaries[102]["best"]["C_hop"] > 0
    assert summaries[102]["best"]["C_cut"] > 0
    assert summaries[170]["best"]["price_U"] == pytest.approx(0.0)
    assert summaries[170]["best"]["r"] == 0 and summaries[170]["best"]["s"] == 2
    assert summaries[170]["best"]["C_swap"] == 2

    # t=1 frames: Rule 90 translated by 1 is Rule102's M2 frame; reflected
    # Rule102 is a GHZ^2 frame.
    r90_s1 = by[90][(0, 1)]
    assert (r90_s1["g"], r90_s1["e_AB"], r90_s1["e_BC"], r90_s1["e_CA"]) == (0, 1, 1, 1)
    assert r90_s1["price_U"] == pytest.approx(LOG2_7)
    r102_r1 = by[102][(1, 0)]
    assert (r102_r1["g"], r102_r1["e_AB"]) == (2, 0)
    assert r102_r1["price_U"] == pytest.approx(2.0)

    # t=2 and t=4 charged table properties
    for t in (2, 4):
        n = 3 * t
        for rule in (90, 102):
            rows_t = enumerate_frames(ring_matrix_from_rule(rule, n, t), t)
            s = summarize_frames(rows_t)
            assert s["min_price_U"] == pytest.approx(2 * t)
            assert s["lab"]["price_L"] == pytest.approx(2 * t)
            if rule == 102:
                assert s["lab"]["price_U"] == pytest.approx(t * LOG2_7)
                assert s["best"]["C_hop"] > 0
                assert s["best"]["C_cut"] > 0
                assert s["best"]["D_lb"] > 0
            else:
                # Rule 90 reaches its cheapest price in the lab frame at cost 0.
                assert s["lab"]["price_U"] == pytest.approx(2 * t)
                assert s["lab"]["C_hop"] == 0


def test_observer_access_past_future_and_six_party():
    for t in (1, 2, 4):
        n = 3 * t
        e90 = past_future_entropy(ring_matrix_from_rule(90, n, t))
        e102 = past_future_entropy(ring_matrix_from_rule(102, n, t))
        e170 = past_future_entropy(ring_matrix_from_rule(170, n, t))
        assert e90 == e102 == 2 * t
        assert e170 == 3 * t

    # Non-power-of-two t=3: 90 and 102 still agree across past|future.
    e90_3 = past_future_entropy(ring_matrix_from_rule(90, 9, 3))
    e102_3 = past_future_entropy(ring_matrix_from_rule(102, 9, 3))
    assert e90_3 == e102_3 == 8

    # At t=1 the six-party temporal-boundary profile separates all three
    # rules by labeled cut entropies (mask 7 = {x_A, y_A, x_B}).
    profiles = {
        rule: temporal_boundary_profile(ring_matrix_from_rule(rule, 3, 1), 1)
        for rule in (90, 102, 170)
    }
    assert profiles[90][7] == 3
    assert profiles[102][7] == 2
    assert profiles[170][7] == 1
    assert profiles[90][6] == 2
    assert profiles[170][6] == 0
    # Multisets of entropies for 90/102 coincide at t=1; labeled profiles differ.
    assert profile_entropy_multiset(profiles[90]) == profile_entropy_multiset(profiles[102])
    eq, _perm = profiles_permutation_equivalent(profiles[90], profiles[102])
    assert eq is True


def test_smallest_nonfactorized_ring_witness_t3():
    t = 3
    n = 9
    F90 = ring_matrix_from_rule(90, n, t)
    F102 = ring_matrix_from_rule(102, n, t)

    comps90 = dependency_components(F90, n)
    comps102 = dependency_components(F102, n)
    assert comps90 == ((18, 1),)
    assert comps102 == ((18, 1),)
    assert factorization_class(comps90, n) == "connected"
    assert factorization_class(comps102, n) == "connected"

    rows90 = enumerate_frames(F90, t)
    rows102 = enumerate_frames(F102, t)
    s90 = summarize_frames(rows90)
    s102 = summarize_frames(rows102)

    # Rule 90 cheap frame (r=0,s=4): g=2, e=(1,1,1), cut rank 4.
    by90 = _frame_rows_by_rs(rows90)
    cheap = by90[(0, 4)]
    assert (cheap["g"], cheap["e_AB"], cheap["e_BC"], cheap["e_CA"]) == (2, 1, 1, 1)
    assert (cheap["s_A"], cheap["s_B"], cheap["s_C"]) == (4, 4, 4)
    assert cheap["price_L"] == 4
    assert cheap["price_U"] == pytest.approx(2 + LOG2_7)
    assert cheap["C_hop"] == 36
    assert cheap["C_cut"] == 9
    assert cheap["D_lb"] == 4
    assert cheap["C_swap"] == 20

    # Every Rule102 frame has cut rank 6, and a GHZ^6 frame attains rank 64.
    assert all(max(r["s_A"], r["s_B"], r["s_C"]) == 6 for r in rows102)
    assert s102["min_price_L"] == 6
    assert s102["min_price_U"] == pytest.approx(6.0)
    assert s102["best"]["g"] == 6
    assert s102["best"]["C_hop"] > 0 and s102["best"]["C_cut"] > 0

    # Certified frame-optimized price gap (log2(64/28) bits).
    gap = s102["min_price_L"] - s90["min_price_U"]
    assert gap == pytest.approx(6.0 - (2.0 + LOG2_7))
    assert gap > 1.19

    # Fixed lab frame also has an interval gap in the opposite direction
    # only in the upper bound; exact lab price for Rule90 is 6.
    assert s90["lab"]["price_L"] == 6 and s90["lab"]["price_U"] == pytest.approx(6.0)
    assert s102["lab"]["price_L"] == 6
    assert s102["lab"]["price_U"] == pytest.approx(3 * LOG2_7)

    # Contrast with t=2 (power of two): collapse and triple factorization.
    n2 = 6
    s90_t2 = summarize_frames(enumerate_frames(ring_matrix_from_rule(90, n2, 2), 2))
    s102_t2 = summarize_frames(enumerate_frames(ring_matrix_from_rule(102, n2, 2), 2))
    assert s90_t2["min_price_U"] == pytest.approx(4.0)
    assert s102_t2["min_price_U"] == pytest.approx(4.0)
    assert dependency_components(ring_matrix_from_rule(90, n2, 2), n2) == ((6, 2),)
    # t=6 repeats the 18-vertex (non-triple) block twice for both rules.
    n6 = 18
    assert dependency_components(ring_matrix_from_rule(90, n6, 6), n6) == ((18, 2),)
    assert dependency_components(ring_matrix_from_rule(102, n6, 6), n6) == ((18, 2),)


def test_open_chain_t3_secondary_witness():
    t = 3
    n = 9
    a102 = analyze_open_rule(102, t)
    a150 = analyze_open_rule(150, t)
    a90 = analyze_open_rule(90, t)
    assert a102["components"] == ((18, 1),)
    assert a150["components"] == ((18, 1),)
    assert a102["factorization"] == "connected"
    assert a150["factorization"] == "connected"
    assert a90["components"] == ((9, 2),)
    assert a102["summary"]["min_price_U"] == pytest.approx(3.0 + LOG2_7)
    assert a150["summary"]["min_price_L"] == 6.0
    gap = a150["summary"]["min_price_L"] - a102["summary"]["min_price_U"]
    assert gap == pytest.approx(3.0 - LOG2_7)
    assert gap > 0.19


def test_scan_helpers_report_connected_gap():
    results = {90: analyze_ring_rule(90, 3), 102: analyze_ring_rule(102, 3)}
    gaps = certified_gaps(results, connected_only=True)
    assert any(g["cheaper"] == 90 and g["expensive"] == 102 for g in gaps)
    assert all(g["gap_lower_bound"] > 1.0 for g in gaps)
