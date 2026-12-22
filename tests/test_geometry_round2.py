"""Round-2 audit tests for the lane-10 N=9,t=3 Rule-90 vs Rule-102 witness.

Exact GF(2)/rational computations; no tolerance or numerical rank is used.
"""

import math
import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import experiments.geometry.round2 as r2
from experiments.geometry.ranks import (
    alder_strassen_direct_sum_rank_lower_bound,
    alder_strassen_rank_lower_bound,
    rule102_rank_bounds,
)


@pytest.fixture(scope="module")
def summary():
    return r2.nine_witness_summary()


def test_rule_matrices_and_dependency_graph_connected():
    n, t = 9, 3
    for rule in (90, 102):
        F = r2.linear_rule_matrix(rule, n, t)
        for j in range(n):
            x = [0] * n
            x[j] = 1
            assert r2.apply_matrix_to_vector(F, x) == r2.evolve_rule_bits(x, rule, t)
        comp = r2.dependency_components(F, n)
        assert comp["connected"] is True
        assert comp["component_sizes"] == [18]
    # Output row permutation cannot change dependency graph connectivity.
    comp = r2.dependency_components(r2.frame_matrix(r2.linear_rule_matrix(90, n, t), 0, 4), n)
    assert comp["connected"] is True


def test_claimed_normal_form_counts_from_definitions(summary):
    assert summary["lab_profiles"]["rule90"] == {"g": 6, "e": (0, 0, 0), "s": (6, 6, 6)}
    assert summary["lab_profiles"]["rule102"] == {"g": 0, "e": (3, 3, 3), "s": (6, 6, 6)}
    assert summary["frame_profiles"]["rule90_0_4"] == {"g": 2, "e": (1, 1, 1), "s": (4, 4, 4)}
    assert summary["frame_profiles"]["rule102_1_1"] == {"g": 6, "e": (0, 0, 0), "s": (6, 6, 6)}
    # The "cut rank 4" in lane-10 prose is log2 rank; the actual flattening rank is 16.
    for p in ("0", "1", "2"):
        cut = summary["direct_cut_spectra"]["frame90_0_4"][p]
        assert cut["rank"] == 16
        assert cut["log2_rank"] == 4
        assert cut["flat"] is True
        assert cut["normalized_squared_value"] == Fraction(1, 16)
        # lab cuts have rank 64, log2 6, flat 1/64
        for lab in ("lab90", "lab102"):
            c = summary["direct_cut_spectra"][lab][p]
            assert c["rank"] == 64
            assert c["log2_rank"] == 6
            assert c["flat"] is True
            assert c["normalized_squared_value"] == Fraction(1, 64)
    assert summary["frame_costs"]["rule90_0_4"] == {
        "C_hop": 36, "C_cut": 9, "D_lb": 4, "C_swap": 20
    }


def test_exact_rank_correction_alder_strassen():
    # Correct Alder-Strassen multiplication-tensor bound is 2 n^2 - 1.
    assert alder_strassen_rank_lower_bound(2) == 7
    assert alder_strassen_rank_lower_bound(4) == 31
    assert alder_strassen_rank_lower_bound(8) == 127
    assert alder_strassen_direct_sum_rank_lower_bound(2, 1) == 28
    assert alder_strassen_direct_sum_rank_lower_bound(3, 1) == 56
    assert alder_strassen_direct_sum_rank_lower_bound(6, 0) == 64
    b2 = rule102_rank_bounds(2)
    assert (b2["exact_rank_lower_bound"], b2["exact_rank_upper_bound"]) == (31, 49)
    b4 = rule102_rank_bounds(4)
    assert (b4["exact_rank_lower_bound"], b4["exact_rank_upper_bound"]) == (511, 2401)


def test_rule90_frame04_exact_rank_and_explicit_construction(summary):
    bounds = summary["dihedral"]["rule90_min"]["bounds"]
    assert bounds["exact_rank"] == 28
    assert bounds["rank_lower_bound"] == 28
    assert bounds["rank_upper_bound"] == 28
    assert bounds["lower_bits"] == pytest.approx(math.log2(28))
    assert summary["explicit_constructions"]["diag4_M2_rank28_terms_verified"] is True
    assert summary["explicit_constructions"]["diag4_M2_term_count"] == 28
    # Explicit restrictions are weaker; M_2^2 cannot be a target by rank monotonicity.
    r = summary["explicit_constructions"]["restrictions"]
    assert r["restriction_to_M2_verified"] is True
    assert r["M2_to_GHZ_projection_verified"] is True
    assert r["restriction_to_diag8_verified"] is True
    assert summary["rank_correction_lemmas"]["alder_strassen_M4"] == 31 > 28


def test_dihedral_optimization_exact_gap(summary):
    d = summary["dihedral"]
    assert d["rule90_min"]["g"] == 2 and d["rule90_min"]["e"] == (1, 1, 1)
    assert d["rule90_min"]["bounds"]["exact_rank"] == 28
    assert d["rule102_min"]["g"] == 6 and d["rule102_min"]["e"] == (0, 0, 0)
    assert d["rule102_min"]["bounds"]["exact_rank"] == 64
    assert d["exact_gap_bits"] == pytest.approx(math.log2(16 / 7))
    assert d["exact_gap_bits"] == pytest.approx(1.192645077942)
    # All other dihedral frames have larger upper/lower bounds.
    for row in r2.dihedral_frame_table(90, 9, 3):
        assert row["bounds"]["upper_bits"] >= math.log2(28) - 1e-12
    for row in r2.dihedral_frame_table(102, 9, 3):
        assert row["bounds"]["lower_bits"] >= 6.0 - 1e-12


def test_arbitrary_output_port_relabeling_gap_exact_one_bit(summary):
    p = summary["arbitrary_output_permutations"]
    assert p["num_assignments"] == 1680
    assert p["rule90_min"]["g"] == 2 and p["rule90_min"]["e"] == (1, 1, 1)
    assert p["rule90_min"]["bounds"]["exact_rank"] == 28
    assert p["rule90_min"]["count"] == 2
    assert p["rule102_min"]["g"] == 3 and p["rule102_min"]["e"] == (1, 1, 1)
    assert p["rule102_min"]["bounds"]["exact_rank"] == 56
    assert p["rule102_min"]["count"] == 12
    assert p["rule90_other_min_lower_bits"] >= 5.0
    assert p["rule102_other_min_lower_bits"] >= 6.0
    assert p["exact_gap_bits"] == pytest.approx(1.0)
    # Check a representative Rule-102 non-dihedral partition directly from definitions.
    F = r2.linear_rule_matrix(102, 9, 3)
    assign = p["rule102_min"]["examples"][0]
    Fp = r2._assign_rows(F, assign)
    prof = r2.normal_form_counts(Fp, 9, 3)
    assert (prof["g"], prof["e"], prof["s"]) == (3, (1, 1, 1), (5, 5, 5))
    T = r2.graph_tensor_from_matrix(Fp, 9, 3)
    for party in range(3):
        cut = r2.exact_party_cut_spectrum(T, party, 9)
        assert cut["rank"] == 32 and cut["log2_rank"] == 5
        assert cut["flat"] is True
        assert cut["normalized_squared_value"] == Fraction(1, 32)
    assert summary["explicit_constructions"]["diag8_M2_rank56_terms_verified"] is True


def test_fixed_lab_robustness_without_cross_party_relabeling(summary):
    f = summary["fixed_lab"]
    assert f["rule90_exact_rank"] == 64
    assert f["rule90_log2_rank"] == 6.0
    assert (f["rule102_rank_lower_bound"], f["rule102_rank_upper_bound"]) == (127, 343)
    assert f["rule102_log2_rank_interval"][0] == pytest.approx(math.log2(127))
    assert f["certified_gap_lower_bits"] == pytest.approx(math.log2(127) - 6.0)
    assert f["certified_gap_lower_bits"] > 0.988


def test_tripod_euclidean_prices_and_beyond_g(summary):
    p = summary["prices"]
    r90 = p["rule90_frame0_4"]
    assert r90["s_sum"] == 12
    assert r90["tripod_price"] == Fraction(34, 3)
    assert r90["tripod_normalized"] == Fraction(17, 4)
    assert r90["euclidean_unit_arm"] == Fraction(12)
    assert r90["euclidean_normalized"] == Fraction(4)
    r102 = p["rule102_frame1_1"]
    assert r102["s_sum"] == 18
    assert r102["tripod_price"] == Fraction(16)
    assert r102["tripod_normalized"] == Fraction(6)
    assert r102["euclidean_unit_arm"] == Fraction(18)
    assert r102["euclidean_normalized"] == Fraction(6)
    # Lab pair has equal local entropies s=(6,6,6): Euclidean price ties at 18,
    # while tripod price distinguishes g=6 (16) from g=0 (18).
    lab90, lab102 = p["lab90"], p["lab102"]
    assert lab90["euclidean_unit_arm"] == lab102["euclidean_unit_arm"] == Fraction(18)
    assert lab90["tripod_price"] == Fraction(16)
    assert lab102["tripod_price"] == Fraction(18)
    assert lab102["tripod_normalized"] == Fraction(27, 4)
    # Tripod/Euclidean prices are lower bounds/obstructions, weaker than exact rank
    # for frame(0,4): 17/4=4.25 < 4 < log2 28=4.807; Rule102 exact rank 64 -> 6.
    assert r90["euclidean_normalized"] == Fraction(4) < r90["tripod_normalized"] == Fraction(17, 4) < math.log2(28)
    assert r90["euclidean_unit_arm"] < r102["euclidean_unit_arm"]
    assert r90["tripod_price"] < r102["tripod_price"]
    # For arbitrary output permutations, Rule102 min has g=3,e=1: tripod=14,
    # normalized 21/4=5.25; Euclidean=15, normalized 5.
    rp = p["rule102_perm_min"]
    assert rp["tripod_price"] == Fraction(14)
    assert rp["euclidean_unit_arm"] == Fraction(15)
    assert rp["tripod_normalized"] == Fraction(21, 4)
    assert rp["euclidean_normalized"] == Fraction(5)
