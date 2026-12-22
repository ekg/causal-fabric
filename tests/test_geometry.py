"""Exact and exact-algebra tests for lane 3 (tensor geometry and bounds).

Run from the repository root:
    python3 -m pytest -q tests/test_geometry.py

All tensor/price checks are exact Q arithmetic.  The only numerical check is
the support-function quadrature convergence test, explicitly tolerance-swept.
"""

import math
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.geometry.exact_linear import det_q, rank_q
from experiments.geometry.geometry_measure import (
    convergence_check,
    half_perimeter,
    normalized_mean_width_midpoint,
)
from experiments.geometry.normal_forms import (
    Counts,
    all_small_counts,
    calibration_counts,
    check_euclidean_identity,
    check_general_price_identity,
    check_null_direction_preserves_s,
    counts_from_s_and_g,
    euclidean_price_from_counts,
    euclidean_price_from_s,
    generalized_shared_label_weights,
    price_from_counts_in_s_form,
)
from experiments.geometry.projections import (
    CONTROL_RULES,
    LOCAL_BASIS,
    NONLINEAR_RULES,
    build_projection_maps,
    run_search_table,
)
from experiments.geometry.ranks import (
    alder_strassen_rank_lower_bound,
    diag_tensor,
    matmul2_tensor,
    rank4_diag_terms,
    reconstruct_rank_terms,
    rule102_rank_bounds,
    rule90_rank,
    strassen_rank7_terms,
    verification_t1,
)
from experiments.geometry.restrictions import (
    cell_map_rule90,
    cell_map_z,
    local_map_full_rank_obstruction,
    price_monotonicity_checks,
    verify_calibration_normal_forms,
    verify_diag7_to_matmul2,
    verify_epr_from_ghz,
    verify_ghz_from_star_edges,
    verify_ghz_from_two_epr,
)
from experiments.geometry.tensors import (
    apply_local_maps,
    cut_spectrum_data,
    evolve_rule,
    group_tensor,
    rule_tensor,
    rule_tensor_raw,
    tensor_product,
)
from experiments.geometry.tripod import (
    EUCLIDEAN_TRIPLE_PRICE_EQUILATERAL_SIDE2,
    PAIR_PRICE_UNIT_ARM,
    TRIPLE_PRICE_UNIT_ARM,
    UNIT_ARM_DISTANCES,
    check_tripod_s_relation,
    min_diagonal_values,
    min_shared_bits_power_of_two,
    normalized_shared_bit_bound,
    omega_parameterized_summary,
    predictions,
    tripod_price,
    tripod_price_s_form,
)

CALIBRATION_DISTANCES = [
    (2, 2, 2),
    (3, 4, 5),
    (2, 3, 5),
    (Fraction(1, 2), Fraction(3, 5), Fraction(7, 10)),
]


# ---------------------------------------------------------------------------
# Tensor conventions and calibration pair cuts
# ---------------------------------------------------------------------------

def test_rule_conventions_match_seed_and_output_shift():
    # Seed convention: Rule 90 and Rule 102 outputs agree up to cyclic shift.
    for t in (1, 2, 4):
        outputs = Counter()
        N = 3 * t
        from itertools import product

        for x in product((0, 1), repeat=N):
            a = evolve_rule(x, 90, t)
            b = evolve_rule(x, 102, t)
            assert a == b[t:] + b[:t]
            assert all(a[i] == (x[(i - t) % N] ^ x[(i + t) % N]) for i in range(N))
            outputs[a] += 1
        assert len(outputs) == 2 ** (2 * t)
        assert set(outputs.values()) == {2 ** t}
        # Output entropy 2t bits for both rules because 90 and 102 outputs differ by a shift.
        assert math.log2(len(outputs)) == 2 * t


def test_rule102_to_rule170_exact_local_permutation():
    T102 = rule_tensor(3, 102, 1, group_size=1)
    T170 = rule_tensor(3, 170, 1, group_size=1)
    m = cell_map_z()
    mapped = apply_local_maps(T102, [m, m, m])
    assert mapped == T170
    assert det_q([[m[(x, y)].get((b, z), 0) for (b, z) in [(0, 0), (0, 1), (1, 0), (1, 1)]]
                  for (x, y) in [(0, 0), (0, 1), (1, 0), (1, 1)]]) == -1


def test_calibration_normal_form_connectors_t1_t2():
    for t in (1, 2):
        report = verify_calibration_normal_forms(t)
        assert report["rule90_mapped_matches_4t_diag"] is True
        assert report["rule102_mapped_matches_matmul_power"] is True
        assert report["rule90_cell_map_det"] != 0
        assert report["rule102_cell_map_det"] != 0
        assert report["rule90_map_scalar_4pow_t"] == 4 ** t


def test_party_cut_spectra_flat_and_ranks_equal_4t():
    for t in (1, 2):
        for rule in (90, 102):
            T = rule_tensor(3 * t, rule, t, group_size=t)
            for party in range(3):
                data = cut_spectrum_data(T, party, 3 * t)
                assert data["rank"] == 4 ** t
                assert math.log2(data["rank"]) == 2 * t
                assert data["scalar_gram"] is True
                assert data["gram_scalar_sq"] == 2 ** t
                assert data["normalized_squared_singular_value"] == Fraction(1, 4 ** t)
                # Flat normalized spectrum sums to 1 over 4^t equal nonzero values.
                assert data["rank"] * data["normalized_squared_singular_value"] == 1


def test_party_cut_ranks_t3_fast():
    t = 3
    T90 = rule_tensor(3 * t, 90, t, group_size=t)
    T102 = rule_tensor(3 * t, 102, t, group_size=t)
    for T in (T90, T102):
        for party in range(3):
            data = cut_spectrum_data(T, party, 3 * t)
            assert data["rank"] == 4 ** t == 64
            assert data["normalized_squared_singular_value"] == Fraction(1, 4 ** t)


# ---------------------------------------------------------------------------
# Euclidean negative control
# ---------------------------------------------------------------------------

def test_euclidean_identity_exact_small_counts_and_distances():
    for counts in all_small_counts(3):
        for d in CALIBRATION_DISTANCES:
            assert check_euclidean_identity(counts, *d)
            # Brief's explicit expression
            s_a, s_b, s_c = counts.s
            lhs = (counts.e_ab * d[0] + counts.e_bc * d[1] + counts.e_ca * d[2]
                   + counts.g * (d[0] + d[1] + d[2]) / 2)
            rhs = (d[0] * (s_a + s_b - s_c)
                   + d[1] * (s_b + s_c - s_a)
                   + d[2] * (s_c + s_a - s_b)) / 2
            assert lhs == rhs
            assert lhs == euclidean_price_from_counts(counts, *d)
            assert rhs == euclidean_price_from_s(counts.s, *d)


def test_general_pair_triple_price_identity():
    for counts in all_small_counts(4):
        for p in (Fraction(2), Fraction(3, 2), Fraction(5)):
            for c in (Fraction(8, 3), Fraction(3), Fraction(7, 4)):
                assert check_general_price_identity(counts, p, c)
                assert counts.price(p, c) == price_from_counts_in_s_form(counts, p, c)


def test_generalized_shared_labels_rational_weights():
    pair_weights = {"AB": Fraction(3, 2), "BC": Fraction(5), "CA": Fraction(0)}
    triple_weight = Fraction(7, 3)
    counts = generalized_shared_label_weights(pair_weights, triple_weight)
    assert counts.s == (
        pair_weights["AB"] + pair_weights["CA"] + triple_weight,
        pair_weights["AB"] + pair_weights["BC"] + triple_weight,
        pair_weights["BC"] + pair_weights["CA"] + triple_weight,
    )
    for d in CALIBRATION_DISTANCES:
        assert check_euclidean_identity(counts, *d)
        lhs = (counts.e_ab * d[0] + counts.e_bc * d[1] + counts.e_ca * d[2]
               + triple_weight * (d[0] + d[1] + d[2]) / 2)
        assert lhs == euclidean_price_from_s(counts.s, *d)


def test_calibration_pair_euclidean_prices_equal_any_geometry():
    for t in (1, 2, 3):
        rule90, rule102 = calibration_counts(t)
        assert rule90.s == (2 * t, 2 * t, 2 * t)
        assert rule102.s == (2 * t, 2 * t, 2 * t)
        for d in CALIBRATION_DISTANCES:
            d_ab, d_bc, d_ca = (Fraction(x) for x in d)
            p90 = euclidean_price_from_counts(rule90, d_ab, d_bc, d_ca)
            p102 = euclidean_price_from_counts(rule102, d_ab, d_bc, d_ca)
            assert p90 == p102 == t * (d_ab + d_bc + d_ca)
            assert euclidean_price_from_s(rule90.s, d_ab, d_bc, d_ca) == p90
        # Also verify for rational coordinates with rational distances (3-4-5 and collinear).
        assert euclidean_price_from_counts(rule90, 3, 4, 5) == euclidean_price_from_counts(rule102, 3, 4, 5)
        assert euclidean_price_from_counts(rule90, 2, 3, 5) == euclidean_price_from_counts(rule102, 2, 3, 5)


def test_null_direction_preserves_s_and_euclidean_price_but_not_tripod():
    assert check_null_direction_preserves_s(Fraction(1), Counts(0, 0, 0, 2))
    base = Counts(e_ab=2, e_bc=3, e_ca=4, g=5)
    for u in (Fraction(1, 2), Fraction(1), Fraction(2)):
        shifted = Counts(base.e_ab + u, base.e_bc + u, base.e_ca + u, base.g - 2 * u)
        assert shifted.s == base.s
        for d in CALIBRATION_DISTANCES:
            assert euclidean_price_from_counts(base, *d) == euclidean_price_from_counts(shifted, *d)
        # Tripod price changes along the null direction by 2u/3:
        # 2*(3u) + (8/3)*(-2u) = 6u - 16u/3 = 2u/3.
        assert tripod_price(shifted) - tripod_price(base) == Fraction(2, 3) * u
    # The calibration pair is the u=1 null shift from two GHZ bits to three EPRs.
    a, b = calibration_counts(1)
    assert Counts(0, 0, 0, 2).s == a.s == b.s
    assert euclidean_price_from_counts(a, *UNIT_ARM_DISTANCES) == euclidean_price_from_counts(b, *UNIT_ARM_DISTANCES)
    assert tripod_price(b) - tripod_price(a) == Fraction(2, 3)


def test_counts_roundtrip():
    for counts in all_small_counts(3):
        s_a, s_b, s_c = counts.s
        recovered = counts_from_s_and_g((s_a, s_b, s_c), counts.g)
        assert recovered == counts


# ---------------------------------------------------------------------------
# Tripod prices, normalization and shared-bit lower bounds
# ---------------------------------------------------------------------------

def test_reported_tripod_values_and_euclidean_contrast():
    assert PAIR_PRICE_UNIT_ARM == 2
    assert TRIPLE_PRICE_UNIT_ARM == Fraction(8, 3)
    assert EUCLIDEAN_TRIPLE_PRICE_EQUILATERAL_SIDE2 == 3
    ghz = Counts(0, 0, 0, 1)
    epr = Counts(1, 0, 0, 0)
    assert tripod_price(ghz) == Fraction(8, 3)
    assert tripod_price(epr) == 2
    # Euclidean half-perimeter on unit-arm tripod leaves (pair distances 2):
    assert euclidean_price_from_counts(ghz, *UNIT_ARM_DISTANCES) == 3
    assert euclidean_price_from_counts(epr, *UNIT_ARM_DISTANCES) == 2
    # Extra branch-point structure is required: 8/3 != 3 for the same leaf metric.
    assert Fraction(8, 3) != Fraction(3)


def test_tripod_s_relation_exact():
    for counts in all_small_counts(4):
        assert check_tripod_s_relation(counts)
        assert tripod_price(counts) == tripod_price_s_form(counts)
        assert tripod_price(counts) == sum(counts.s) - counts.g / 3
        assert 3 * tripod_price(counts) == 6 * counts.e_total + 8 * counts.g
        assert 3 * tripod_price(counts) == 3 * sum(counts.s) - counts.g


def test_tripod_predictions_and_gaps():
    for t in range(1, 9):
        pred = predictions(t)
        assert pred["tripod_price_rule90"] == Fraction(16, 3) * t
        assert pred["tripod_price_rule102"] == 6 * t
        assert pred["euclidean_unit_arm_rule90"] == 6 * t
        assert pred["euclidean_unit_arm_rule102"] == 6 * t
        assert pred["euclidean_normalized_rule90"] == 2 * t
        assert pred["euclidean_normalized_rule102"] == 2 * t
        assert pred["tripod_normalized_rule90"] == 2 * t
        assert pred["tripod_normalized_rule102"] == Fraction(9, 4) * t
        assert pred["raw_gap_102_minus_90"] == Fraction(2, 3) * t
        assert pred["normalized_gap_102_minus_90"] == Fraction(1, 4) * t
        assert pred["expected_raw_rule90"] == Fraction(16, 3) * t
        assert pred["expected_raw_rule102"] == 6 * t
        assert pred["expected_normalized_rule90"] == 2 * t
        assert pred["expected_normalized_rule102"] == Fraction(9, 4) * t
        assert pred["expected_raw_gap"] == Fraction(2, 3) * t
        assert pred["expected_normalized_gap"] == Fraction(1, 4) * t
        assert pred["rule90_exact_diagonal_values"] == 4 ** t
        # Normalization by the GHZ tripod price 8/3:
        assert normalized_shared_bit_bound(pred["tripod_price_rule90"]) == 2 * t
        assert normalized_shared_bit_bound(pred["tripod_price_rule102"]) == Fraction(9, 4) * t


def test_omega_parameterized_summary():
    s = omega_parameterized_summary()
    assert s["rule90_shared_bits_per_triple"] == 2
    assert s["rule102_shared_bits_per_triple"] == "omega"
    assert s["trivial_asymptotic_rank_lower_bound_on_omega"] == 2
    assert s["tripod_conditional_lower_bound_on_omega"] == Fraction(9, 4)
    assert s["t1_exact_rank_rule90"] == 4
    assert s["t1_exact_rank_rule102"] == 7
    assert "not an algorithm" in s["obstruction_not_protocol"]
    assert "2 versus omega" in s["comparison"]


def test_shared_bit_lower_bound_rounding_exact():
    for t in range(1, 9):
        lb = Fraction(9, 4) * t
        k = min_shared_bits_power_of_two(lb)
        assert k == math.ceil(9 * t / 4)
        assert Fraction(k) >= lb
        assert Fraction(k - 1) < lb
        # Exact minimum integer d with d >= 2^(9t/4) iff d^4 >= 2^(9t).
        d = min_diagonal_values(lb)
        assert d ** 4 >= 2 ** (9 * t)
        assert (d - 1) ** 4 < 2 ** (9 * t)
        # Rule 90 exact diagonal dimension 4^t has log2 = 2t, achieving its bound.
        assert min_diagonal_values(Fraction(2 * t)) == 4 ** t
        # t=1: 9/4 bits; power-of-two bits k=3 (d=8), general d=5; exact rank is 7.
        if t == 1:
            assert k == 3
            assert d == 5


def test_t1_exact_rank_vs_tripod_and_euclidean_bounds():
    # Exact rank at t=1 is 4 (Rule 90/diag_4) and 7 (Rule 102/<2,2,2>).
    assert rule90_rank(1) == 4
    assert verification_t1()["matmul2_exact_rank_established"] == 7
    # Rule 90: exact shared-label cost log2(4)=2, tripod normalized bound 2.
    assert normalized_shared_bit_bound(predictions(1)["tripod_price_rule90"]) == 2
    # Rule 102: tripod lower bound 9/4; Euclidean lower bound 2; exact rank 7 > 5 >= 4.
    assert normalized_shared_bit_bound(predictions(1)["tripod_price_rule102"]) == Fraction(9, 4)
    assert predictions(1)["euclidean_normalized_rule102"] == 2
    assert min_diagonal_values(Fraction(9, 4)) == 5
    assert min_shared_bits_power_of_two(Fraction(9, 4)) == 3
    assert 2 ** 3 >= 7 >= 5 >= 4


# ---------------------------------------------------------------------------
# Exact ranks, decompositions and rank hierarchy
# ---------------------------------------------------------------------------

def test_strassen_and_diag4_decompositions_exact():
    report = verification_t1()
    assert report["diag4_rank4_decomposition_matches"] is True
    assert report["matmul2_rank7_decomposition_matches"] is True
    assert report["diag4_flattening_ranks"] == [4, 4, 4]
    assert report["matmul2_flattening_ranks"] == [4, 4, 4]
    assert report["diag4_exact_rank"] == 4
    assert report["matmul2_exact_rank_established"] == 7
    assert report["matmul2_border_rank_established"] == 7
    assert report["matmul2_asymptotic_rank"] == "2^omega"
    # Reconstruct explicitly and compare.
    assert reconstruct_rank_terms(rank4_diag_terms()) == diag_tensor(4)
    assert reconstruct_rank_terms(strassen_rank7_terms()) == matmul2_tensor()
    # Rank lower bound by flattening rank is 4 for both at t=1.
    for party in range(3):
        from experiments.geometry.tensors import flattening_rank_q
        T90 = rule_tensor(3, 90, 1, group_size=1)
        T102 = rule_tensor(3, 102, 1, group_size=1)
        assert flattening_rank_q(T90, party) == 4
        assert flattening_rank_q(T102, party) == 4


def test_rank_bounds_scaled_and_rank_hierarchy_separation():
    for t in (1, 2, 4):
        b = rule102_rank_bounds(t)
        assert b["t"] == t
        assert b["n"] == 2 ** t
        assert b["exact_rank_upper_bound"] == 7 ** t
        assert b["exact_rank_lower_bound"] <= b["exact_rank_upper_bound"]
        assert rule90_rank(t) == 4 ** t
        if t == 1:
            assert b["exact_rank"] == 7
            assert b["exact_rank_lower_bound"] == 7
            assert b["border_rank_t1"] == 7
        else:
            assert b["exact_rank"] is None
            assert b["exact_rank_lower_bound"] == alder_strassen_rank_lower_bound(2 ** t)
            assert b["exact_rank_lower_bound"] > 4 ** t  # strict separation from Rule 90 rank
        assert b["asymptotic_rank_log2_per_triple"] == "omega"
        assert b["asymptotic_rank_log2_total"] == "omega*t"
    # Distinguish: exact/border=7 at t=1, asymptotic rank 2^omega <= 7 (not asserted equal).
    assert "do not conflate" in rule102_rank_bounds(2)["note"].lower()


# ---------------------------------------------------------------------------
# Restrictions, protocols and price obstructions
# ---------------------------------------------------------------------------

def test_exact_small_resource_restrictions():
    out, expected = verify_ghz_from_two_epr()
    assert out == expected
    out, expected = verify_ghz_from_star_edges()
    assert out == expected
    out, expected = verify_epr_from_ghz()
    assert out == expected
    out, expected = verify_diag7_to_matmul2()
    assert out == expected


def test_price_monotonicity_on_known_restrictions():
    checks = price_monotonicity_checks()
    assert len(checks) == 4
    for row in checks:
        assert row["euclidean_ok"] is True
        assert row["tripod_ok"] is True
    # The two-EPR and star-edge constructions are protocols from pair resources
    # to GHZ; their resource prices bound GHZ from above, consistent with prices.
    two_epr = checks[0]
    assert two_epr["tripod_resource"] == 4 and two_epr["tripod_target"] == Fraction(8, 3)
    star = checks[1]
    assert star["euclidean_resource"] == star["euclidean_target"] == 3
    assert star["tripod_resource"] == 3 > star["tripod_target"] == Fraction(8, 3)


def test_calibration_obstruction_and_negative_control_logic():
    ob = local_map_full_rank_obstruction()
    assert ob["T90_party_flattening_ranks"] == [4, 4, 4]
    assert ob["T102_party_flattening_ranks"] == [4, 4, 4]
    assert ob["local_dimensions"] == [4, 4, 4]
    assert ob["T90_exact_rank"] == 4
    assert ob["T102_exact_rank_established"] == 7
    assert ob["any_restriction_between_calibration_pair"] is False
    # Price-layer distinction: Euclidean ties the pair; tripod obstructs 90 -> 102.
    p90 = predictions(1)["tripod_price_rule90"]
    p102 = predictions(1)["tripod_price_rule102"]
    e90 = predictions(1)["euclidean_unit_arm_rule90"]
    e102 = predictions(1)["euclidean_unit_arm_rule102"]
    assert e90 == e102 == 6
    assert p90 == Fraction(16, 3) < p102 == 6
    assert p90 < p102  # monotone price obstructs T90 restricting to T102
    assert not (p90 >= p102)
    assert p102 >= p90  # no price obstruction in the reverse direction
    # Euclidean gives no obstruction in either direction (equal prices).


# ---------------------------------------------------------------------------
# Nonlinear local-projection search and its stated limits
# ---------------------------------------------------------------------------

def test_nonlinear_projection_search_table():
    table = run_search_table(NONLINEAR_RULES + CONTROL_RULES)
    for rule in NONLINEAR_RULES:
        row = table[rule]
        assert row["flattening_ranks"] == [4, 4, 4]
        assert "GHZ" in row["single_copy_resources"]
        assert row["block"]["block_two_copy_verified"] is True
        assert row["block"]["block_two_copy_resource"] == "diag_4 (=2 GHZ bits)"
        assert row["block"]["tripod_price_lower_bound_two_copies"] == Fraction(16, 3)
        # Verify the single-copy GHZ witness maps to the canonical GHZ array.
        T = rule_tensor(3, rule, 1, group_size=1)
        witness = row["single_copy_resources"]["GHZ"]
        maps = build_projection_maps(witness)
        out = apply_local_maps(T, maps)
        assert out == {(0, 0, 0): Fraction(1), (1, 1, 1): Fraction(1)}
        # At least one EPR pair projection exists as well.
        assert any(name.startswith("EPR_") for name in row["single_copy_resources"])
    # Named nonlinear W witnesses appear for 30, 45, 110 in this bounded search.
    for rule in (30, 45, 110):
        assert "W" in table[rule]["single_copy_resources"]
    # Trivial controls are rank-1 product tensors: no entangled resource can be
    # restricted from any tensor power (rank monotonicity).
    for rule in (0, 204):
        row = table[rule]
        assert row["flattening_ranks"] == [1, 1, 1]
        assert "GHZ" not in row["single_copy_resources"]
        assert row["block"]["rank_one_product_tensor"] is True
        assert row["block"]["no_entangled_resource_restriction_any_copy"] is True
        assert row["block"]["block_two_copy_verified"] is False
    # Scope: the search only covers 15^3 coordinate projections per single copy.
    assert LOCAL_BASIS == [(0, 0), (0, 1), (1, 0), (1, 1)]


def test_nonlinear_search_failed_witness_scope():
    # Rule 105 has no W coordinate projection in this search, but does have GHZ.
    table = run_search_table([105])
    assert "W" not in table[105]["single_copy_resources"]
    assert "GHZ" in table[105]["single_copy_resources"]
    # This absence is a finite-search statement, not a no-restriction theorem:
    # only coordinate projections were examined, and no price for the nonlinear
    # tensor is inferred from the wire picture.
    assert table[105]["flattening_ranks"] == [4, 4, 4]


# ---------------------------------------------------------------------------
# Support-function / hyperplane-cut integral (numerically supported support check)
# ---------------------------------------------------------------------------

def test_mean_width_integral_matches_half_perimeter_numeric():
    cases = [
        ([(0.0, 0.0), (3.0, 0.0)], 3.0),                 # segment (pair cost = distance)
        ([(0.0, 0.0), (4.0, 0.0), (0.0, 3.0)], 6.0),    # 3-4-5 triangle half perimeter 6
        ([(0.0, 0.0), (2.0, 0.0), (5.0, 0.0)], 5.0),    # collinear
        ([(0.0, 0.0), (2.0, 0.0), (1.0, math.sqrt(3.0))], 3.0),  # equilateral side 2 -> 3
    ]
    for pts, expected in cases:
        assert half_perimeter(pts) == pytest.approx(expected, abs=1e-12)
        rows = convergence_check(pts, expected, ns=(1000, 2000, 4000))
        for row in rows:
            assert row["abs_error"] < 1e-4
        # Midpoint error should decrease by about 4x when n doubles.
        assert rows[-1]["abs_error"] < rows[-2]["abs_error"]
        assert rows[-1]["abs_error"] == pytest.approx(rows[-2]["abs_error"] / 4.0, rel=0.05)
    # Unit-arm tripod leaves: Euclidean half-perimeter is 3, not the reported 8/3.
    assert normalized_mean_width_midpoint([(0, 0), (2, 0), (1, math.sqrt(3))], 4000) == pytest.approx(3.0, abs=1e-4)
