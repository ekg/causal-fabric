"""Round-2 matroid/stabilizer follow-up tests.

Part 1 independently reproduces lane 10's N=9,t=3 dihedral frame counts from
the raw GF(2) rule definition.  Part 2 tests the exact Toeplitz/kernel
characterization of periodic ordinary-time Rule 90.  Part 3 tests the exact
bounded-size tensor-product decompositions behind the N=9,t=3 witness.
"""

from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
MATROID_DIR = REPO_ROOT / "experiments" / "matroids"
if str(MATROID_DIR) not in sys.path:
    sys.path.insert(0, str(MATROID_DIR))

import ca_families
import gf2
import round2
import stabilizer


RULE90_EXPECTED = [
    (0, 0, 6, 0, 0, 0, 6, 6, 6),
    (0, 1, 2, 2, 2, 2, 6, 6, 6),
    (0, 2, 4, 1, 1, 1, 6, 6, 6),
    (0, 3, 2, 2, 2, 2, 6, 6, 6),
    (0, 4, 2, 1, 1, 1, 4, 4, 4),
    (0, 5, 2, 1, 1, 1, 4, 4, 4),
    (0, 6, 2, 2, 2, 2, 6, 6, 6),
    (0, 7, 4, 1, 1, 1, 6, 6, 6),
    (0, 8, 2, 2, 2, 2, 6, 6, 6),
    (1, 0, 0, 4, 2, 2, 6, 6, 4),
    (1, 1, 2, 2, 2, 2, 6, 6, 6),
    (1, 2, 0, 2, 4, 2, 4, 6, 6),
    (1, 3, 0, 2, 4, 2, 4, 6, 6),
    (1, 4, 2, 2, 2, 2, 6, 6, 6),
    (1, 5, 0, 2, 2, 4, 6, 4, 6),
    (1, 6, 0, 2, 2, 4, 6, 4, 6),
    (1, 7, 2, 2, 2, 2, 6, 6, 6),
    (1, 8, 0, 4, 2, 2, 6, 6, 4),
]

RULE102_EXPECTED = [
    (0, 0, 0, 3, 3, 3, 6, 6, 6),
    (0, 1, 0, 3, 3, 3, 6, 6, 6),
    (0, 2, 0, 3, 3, 3, 6, 6, 6),
    (0, 3, 2, 2, 2, 2, 6, 6, 6),
    (0, 4, 0, 3, 3, 3, 6, 6, 6),
    (0, 5, 0, 3, 3, 3, 6, 6, 6),
    (0, 6, 0, 3, 3, 3, 6, 6, 6),
    (0, 7, 0, 3, 3, 3, 6, 6, 6),
    (0, 8, 0, 3, 3, 3, 6, 6, 6),
    (1, 0, 2, 2, 2, 2, 6, 6, 6),
    (1, 1, 6, 0, 0, 0, 6, 6, 6),
    (1, 2, 2, 2, 2, 2, 6, 6, 6),
    (1, 3, 2, 2, 2, 2, 6, 6, 6),
    (1, 4, 6, 0, 0, 0, 6, 6, 6),
    (1, 5, 2, 2, 2, 2, 6, 6, 6),
    (1, 6, 2, 2, 2, 2, 6, 6, 6),
    (1, 7, 6, 0, 0, 0, 6, 6, 6),
    (1, 8, 2, 2, 2, 2, 6, 6, 6),
]


def test_raw_rule_matrices_match_ca_families_conventions():
    for rule in (90, 102, 170):
        for N in (3, 6, 9):
            for t in (1, 2, 3):
                assert round2.raw_periodic_map_rows(rule, N, t) == \
                    ca_families.periodic_map_rows(N, rule, t)


def test_n9_t3_every_dihedral_frame_matches_lane10():
    data = round2.crosscheck_n9_t3()
    for rule, expected in ((90, RULE90_EXPECTED), (102, RULE102_EXPECTED)):
        block = data[f"rule_{rule}"]
        assert block["original_components"] == (18,)
        rows = block["frames"]
        assert len(rows) == 18
        got = [
            (row["r"], row["s"], row["g"], row["e_AB"], row["e_BC"], row["e_CA"],
             row["s_A"], row["s_B"], row["s_C"])
            for row in rows
        ]
        assert got == expected
        assert all(row["components"] == (18,) for row in rows)
        assert all(row["map_rank"] == 8 for row in rows)
    # Every Rule-102 frame has max s = 6 (in fact all three s entries are 6).
    for row in data["rule_102"]["frames"]:
        assert row["s_A"] == row["s_B"] == row["s_C"] == 6
        assert max(row["s_A"], row["s_B"], row["s_C"]) == 6
    assert data["rule_102"]["min_max_s"] == data["rule_102"]["max_max_s"] == 6

    # Rule-90 frame (0,4): g=2, e=(1,1,1), s=(4,4,4), l=(2,2,2).
    special = data["rule_90_frame_0_4"]
    assert special["frame"] == [0, 4]
    assert (special["g"], special["e_AB"], special["e_BC"], special["e_CA"]) == (
        2, 1, 1, 1
    )
    assert special["s"] == [4, 4, 4]
    assert special["l"] == [2, 2, 2]
    assert special["component_sizes"] == (18,)
    # Cut "rank 4" is log2 flattening rank; the 0/1 flattening matrix has rank 16.
    for cut in special["cuts"]:
        assert cut["log2_rank"] == 4
        assert cut["flattening_rank"] == 16
        assert cut["distinct_rows"] == 16
        assert cut["gf2_support_rank"] == 16
        assert cut["rational_support_rank"] == 16
        assert cut["flat_spectrum"] is True
        assert cut["dim_proj_party"] + cut["dim_proj_complement"] - 9 == 4

    # Certified price comparison from counts/log2(7).
    # Rule 90 frame (0,4): lower=4, upper=2+log2(7).
    # Rule 102 best frames (1,1),(1,4),(1,7): g=6,e=0 => exact price 6.
    r102 = data["rule_102"]["frames"]
    exact6 = [row for row in r102 if row["g"] == 6 and
              (row["e_AB"], row["e_BC"], row["e_CA"]) == (0, 0, 0)]
    assert [(row["r"], row["s"]) for row in exact6] == [(1, 1), (1, 4), (1, 7)]
    assert 6.0 - (2.0 + math.log2(7.0)) > 0.0
    # Exact inequality 6 > 2 + log2(7) <=> 16 > 7.
    assert 16 > 7


def test_rule90_ordinary_time_symbolic_characterization():
    # Direct graph-state counts for t=1..24 equal the Toeplitz kernel formula.
    for t in range(1, 25):
        gamma = round2.rule90_gamma_toeplitz(t)
        c = ca_families.periodic_graph_counts(3 * t, t, 90)
        assert c.g == 2 * gamma
        assert c.e_tuple == (t - gamma,) * 3
        assert c.s_tuple == (2 * t, 2 * t, 2 * t)
        assert c.l_tuple == (0, 0, 0)
        assert round2.rule90_ordinary_g_formula(t) == 2 * gamma

    # Scaling g(2t)=2g(t): verified exactly from the formula for t <= 64.
    for t in range(1, 65):
        assert round2.rule90_gamma_toeplitz(2 * t) == 2 * round2.rule90_gamma_toeplitz(t)

    # First deviations from the naive g=2t formula.
    assert round2.rule90_ordinary_g_formula(3) == 6  # still equals 2t
    assert round2.rule90_ordinary_g_formula(5) == 6  # 2t=10
    assert round2.rule90_ordinary_g_formula(7) == 2  # 2t=14
    assert round2.rule90_ordinary_g_formula(9) == 6
    gammas = [round2.rule90_gamma_toeplitz(t) for t in range(1, 33)]
    assert gammas == [
        1, 2, 3, 4, 3, 6, 1, 8, 3, 6, 3, 12, 3, 2, 3, 16,
        3, 6, 5, 12, 3, 6, 5, 24, 5, 6, 3, 4, 7, 6, 1, 32,
    ]
    # Proved special families from L/M:
    for k in range(0, 8):
        t = 1 << k
        assert round2.rule90_gamma_toeplitz(t) == t
    for k in range(1, 9):
        t = (1 << k) - 1
        expected = 1 if k % 2 == 1 else 3
        assert round2.rule90_gamma_toeplitz(t) == expected
    for k in range(1, 8):
        assert round2.rule90_gamma_toeplitz((1 << k) + 1) == 3


def test_n9_t3_bounded_factor_algebraic_decompositions():
    fact = round2.factorization_assessment_n9_t3()
    # Signatures are (s_A,s_B,s_C,g,e_AB,e_AC,e_BC,l_A,l_B,l_C).
    assert fact["Rule90_lab"] == (6, 6, 6, 6, 0, 0, 0, 0, 0, 0)
    assert fact["Rule90_frame_0_4"] == (4, 4, 4, 2, 1, 1, 1, 2, 2, 2)
    assert fact["Rule102_lab"] == (6, 6, 6, 0, 3, 3, 3, 0, 0, 0)
    assert fact["Rule102_frame_1_1"] == (6, 6, 6, 6, 0, 0, 0, 0, 0, 0)
    assert fact["Rule102_frame_0_3"] == (6, 6, 6, 2, 2, 2, 2, 0, 0, 0)
    assert fact["cube_Rule90_t1_matches_Rule90_lab"] is True
    assert fact["cube_Rule102_t1_matches_Rule102_lab"] is True
    assert fact["Rule90_t1_times_Rule102_t1_times_locals_matches_frame_0_4"] is True
    assert fact["cube_Rule90_t1_matches_Rule102_frame_1_1"] is True

    classes = fact["all_frames_counts_classes"]
    assert len(classes) == 10
    total_frames = sum(len(c["frames_r_s"]) for c in classes)
    assert total_frames == 36
    # Rule 90 lab and Rule 102 best frames are the same stabilizer LC class.
    r90_lab_class = [c for c in classes if c["rule"] == 90 and c["g"] == 6]
    assert len(r90_lab_class) == 1
    assert r90_lab_class[0]["frames_r_s"] == [(0, 0)]
    r102_g6 = [c for c in classes if c["rule"] == 102 and c["g"] == 6]
    assert len(r102_g6) == 1
    assert r102_g6[0]["frames_r_s"] == [(1, 1), (1, 4), (1, 7)]


def test_tensor_product_stabilizer_direct_sum_is_lagrangian():
    # Sanity check on the direct-sum helper used for the factorization claims.
    L90, p90, n90 = round2._t1_graph_space(90)
    Lcube, pcube, ncube = round2.direct_sum_stabilizer([(L90, n90, p90)] * 3)
    assert ncube == 18
    assert stabilizer.is_lagrangian(Lcube, ncube)
    c = stabilizer.tripartite_counts(Lcube, pcube, ncube)
    assert (c.g, c.e_tuple, c.s_tuple, c.l_tuple) == (
        6, (0, 0, 0), (6, 6, 6), (0, 0, 0)
    )
