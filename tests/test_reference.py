"""Acceptance tests for the reference lane implementation.

These tests are written from the definitions in BRIEF.md / context.md and were
developed independently of seed.py.  The final seed test simply runs the
untouched seed as a cross-check.
"""

from __future__ import annotations

import json
import subprocess
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.reference.ca import (  # noqa: E402
    RULE_DEFINITIONS,
    bits,
    evolve,
    frobenius_matrix_checks,
    gf2_apply,
    gf2_identity,
    gf2_matmul,
    gf2_power,
    gf2_shift,
    graph_tensor,
    graph_tensor_from_linear_rows,
    linear_rule_coefficients,
    linear_rule_matrix,
    mask_to_state,
    output_distribution,
    party_cut_partitions,
    party_legs,
    rotate_left,
    rule_output,
    scaled_output_checks,
    state_to_mask,
    support_is_gf2_subspace,
    entropy_bits_from_counts,
)
from experiments.reference.calibration import (  # noqa: E402
    analyze_party_cut,
    apply_cnot_all_parties,
    copy_tensor,
    cnot_party_matrix,
    fanout_network_tensor,
    ghz4_parties,
    ghz4_rank4_terms,
    ghz4_tensor,
    ordered_graph_tensor,
    party_cut_spectra,
    rule170_triangle_expected,
    rule90_ghz2_dense_expected,
    rule90_ghz2_expected,
    rule90_normal_form_stages,
    rule90_parity_tensor,
    rule90_sign_gate_matrix,
    spatial_block_gluing_tensor,
    strassen_rank7_terms,
    swap_party_matrix,
    temporal_gluing_tensor,
    triangle_parties,
    triangle_to_rule170,
    verify_three_party_decomposition,
)
from experiments.reference.fixture import (  # noqa: E402
    FIXTURE_PATH,
    build_fixture,
    cached_party_cut_spectra,
)
from experiments.reference.tensors import (  # noqa: E402
    SparseTensor,
    exact_rank_rational,
    find_scalar_identity,
    flatten_rows,
    gram_matrix_from_rows,
    is_scalar_identity,
    multiply_tensors,
    tensor_equal,
)


# ----------------------------------------------------------------------
# Rule interpretations and CA evolution
# ----------------------------------------------------------------------
def test_rule_definitions_match_extension_convention():
    expected_set_bits = {
        90: {1, 3, 4, 6},
        102: {1, 2, 5, 6},
        170: {1, 3, 5, 7},
    }
    for rule, expected_bits in expected_set_bits.items():
        assert {
            (4 * left + 2 * center + right)
            for left, center, right in product((0, 1), repeat=3)
            if rule_output(rule, left, center, right)
        } == expected_bits
        named = RULE_DEFINITIONS[rule]["function"]
        for left, center, right in product((0, 1), repeat=3):
            assert named(left, center, right) == rule_output(rule, left, center, right)


def test_evolve_matches_named_three_cell_examples():
    state = (1, 0, 1)
    assert evolve(state, 90, 1) == (1, 0, 1)  # x_{i-1} XOR x_{i+1}
    assert evolve(state, 102, 1) == (1, 1, 0)  # x_i XOR x_{i+1}
    assert evolve(state, 170, 1) == (0, 1, 1)  # x_{i+1}
    # Nonlinear control: rule 30 on a 5-ring should follow the truth table.
    state5 = (1, 0, 1, 1, 0)
    expected = tuple(
        rule_output(
            30,
            state5[(i - 1) % 5],
            state5[i],
            state5[(i + 1) % 5],
        )
        for i in range(5)
    )
    assert evolve(state5, 30, 1) == expected
    assert evolve(state5, 30, 0) == state5


def test_linear_rule_coefficients_and_matrices():
    assert linear_rule_coefficients(90) == (1, 0, 1)
    assert linear_rule_coefficients(102) == (0, 1, 1)
    assert linear_rule_coefficients(170) == (0, 0, 1)
    with pytest.raises(ValueError):
        linear_rule_coefficients(30)
    for rule in (90, 102, 170):
        for n in (3, 4, 5):
            matrix = linear_rule_matrix(rule, n)
            for x in bits(n):
                direct = evolve(x, rule, 1)
                from_matrix = mask_to_state(gf2_apply(matrix, state_to_mask(x)), n)
                assert from_matrix == direct


def test_rotate_left_direction_matches_definition():
    assert rotate_left((0, 1, 2, 3), 1) == (1, 2, 3, 0)
    assert rotate_left((0, 1, 2, 3), 5) == (1, 2, 3, 0)


# ----------------------------------------------------------------------
# Sparse graph tensors and exact amplitude handling
# ----------------------------------------------------------------------
def test_graph_tensor_support_is_gf2_subspace_for_linear_rules():
    for rule in (90, 102, 170):
        tensor = graph_tensor(rule, 3, 1)
        assert len(tensor.entries) == 8
        assert set(tensor.entries.values()) == {1}
        ok, dim = support_is_gf2_subspace(tensor)
        assert ok and dim == 3
        from_matrix = graph_tensor_from_linear_rows(linear_rule_matrix(rule, 3), 1)
        assert tensor_equal(tensor, from_matrix)


def test_graph_tensor_supports_complex_amplitudes_exactly():
    tensor = graph_tensor(90, 3, 1, amplitude=1j)
    assert len(tensor.entries) == 8
    assert set(tensor.entries.values()) == {1j}
    assert tensor.norm_squared() == 8
    unscaled = graph_tensor(90, 3, 1)
    assert set(tensor.entries) == set(unscaled.entries)


def test_sparse_tensor_complex_gram_conjugation_and_phase_gate():
    # Minimal GHZ-like state with an explicit complex phase.
    tensor = SparseTensor(
        ("a", "b", "c"),
        {(0, 0, 0): 1, (1, 1, 1): 1j},
    )
    rows = flatten_rows(tensor, ("a",), ("b", "c"))
    keys, gram = gram_matrix_from_rows(rows, [(0,), (1,)])
    assert keys == [(0,), (1,)]
    assert gram == [[1, 0], [0, 1]]
    assert exact_rank_rational(gram) == 2
    # Local diagonal phase gate keeps the support and changes amplitudes.
    phase = ((1, 0), (0, 1j))
    phased = tensor.apply_matrix(("a",), phase)
    assert phased.entries[(0, 0, 0)] == 1
    assert phased.entries[(1, 1, 1)] == -1
    # Addition cancels exact zeros.
    zeroed = tensor.add(tensor.scale(-1))
    assert zeroed.entries == {}


def test_local_matrix_action_convention_and_hadamard():
    # H on the first leg of |00> + |11>.
    tensor = copy_tensor(("a", "b"))
    transformed = tensor.hadamard("a")
    assert transformed.entries == {
        (0, 0): 1,
        (0, 1): 1,
        (1, 0): 1,
        (1, 1): -1,
    }
    # Party basis convention: local index is 2*first_bit + second_bit.
    cnot = cnot_party_matrix()
    assert cnot == (
        (1, 0, 0, 0),
        (0, 1, 0, 0),
        (0, 0, 0, 1),
        (0, 0, 1, 0),
    )
    assert swap_party_matrix() == (
        (1, 0, 0, 0),
        (0, 0, 1, 0),
        (0, 1, 0, 0),
        (0, 0, 0, 1),
    )
    # Both party permutations are involutions.
    for old in range(4):
        x, y = (old >> 1) & 1, old & 1
        first = (x << 1) | (x ^ y)
        fx, fz = (first >> 1) & 1, first & 1
        second = (fx << 1) | (fx ^ fz)
        assert second == old
        u, v = (old >> 1) & 1, old & 1
        swapped = (v << 1) | u
        su, sv = (swapped >> 1) & 1, swapped & 1
        assert ((sv << 1) | su) == old


# ----------------------------------------------------------------------
# Rule 90 explicit unnormalized transform and scalar
# ----------------------------------------------------------------------
def test_rule90_parity_form_matches_local_cnot_formula():
    stages = rule90_normal_form_stages()
    assert tensor_equal(stages["parity"], rule90_parity_tensor())
    parity = stages["parity"]
    assert len(parity.entries) == 8
    for key, amp in parity.entries.items():
        x0, z0, x1, z1, x2, z2 = key
        p = x0 ^ x1 ^ x2
        assert (z0, z1, z2) == (p, p, p)
        assert amp == 1


def test_rule90_unnormalized_hadamard_and_sign_gate_give_scalar4():
    stages = rule90_normal_form_stages()
    after_h = stages["after_hadamard"]
    assert after_h.entries == {
        (0, 0, 0, 0, 0, 0): 4,
        (0, 1, 0, 1, 0, 1): 4,
        (1, 0, 1, 0, 1, 0): 4,
        (1, 1, 1, 1, 1, 1): -4,
    }
    final = stages["final"]
    expected = rule90_ghz2_expected()
    assert tensor_equal(final, expected)
    assert set(final.entries.values()) == {4}
    assert len(final.entries) == 4
    for qb, qz in bits(2):
        assert final.entries[(qb, qz, qb, qz, qb, qz)] == 4
    # Explicit 4x4x4 party array equality (integer arithmetic).
    parties = (("b0", "z0"), ("b1", "z1"), ("b2", "z2"))
    assert final.party_array(parties) == rule90_ghz2_dense_expected()
    # Unnormalized H on three legs scales norm_squared by 2**3 = 8.
    raw_norm = stages["raw"].norm_squared()
    assert raw_norm == 8
    assert final.norm_squared() == raw_norm * 8
    # Diagonal sign gate matrix convention: (-1)^(b*z) in basis (b, z).
    assert rule90_sign_gate_matrix() == (
        (1, 0, 0, 0),
        (0, 1, 0, 0),
        (0, 0, 1, 0),
        (0, 0, 0, -1),
    )


def test_rule90_normal_form_equals_two_ghz_copies():
    # G = |000> + |111>; G (x) G regrouped by party pairs (b_i, z_i).
    g_b = copy_tensor(("b0", "b1", "b2"))
    g_z = copy_tensor(("z0", "z1", "z2"))
    two_copies = multiply_tensors(g_b, g_z).reorder(
        ("b0", "z0", "b1", "z1", "b2", "z2")
    )
    assert tensor_equal(two_copies.scale(4), rule90_ghz2_expected())


def test_three_party_cut_gram_spectra_t1_exact():
    for rule in (90, 102, 170):
        tensor = graph_tensor(rule, 3, 1)
        assert tensor.norm_squared() == 8
        cuts = party_cut_spectra(tensor, 3, 1)
        assert set(cuts) == {"A|BC", "B|AC", "C|AB"}
        for cut_name, summary in cuts.items():
            assert summary["dimension"] == 4
            assert summary["flat_gram"] is True
            assert summary["rank"] == 4
            assert summary["gram_scalar"] == 2
            assert summary["gram"] == [
                [2, 0, 0, 0],
                [0, 2, 0, 0],
                [0, 0, 2, 0],
                [0, 0, 0, 2],
            ]
            assert summary["normalized_squared_schmidt_each"] == Fraction(1, 4)
            assert summary["entropy_bits"] == 2
            # Four normalized squared coefficients sum to one.
            assert 4 * summary["normalized_squared_schmidt_each"] == 1


def test_t1_party_cut_spectra_identical_for_90_102_170():
    summaries = {rule: party_cut_spectra(graph_tensor(rule, 3, 1), 3, 1) for rule in (90, 102, 170)}
    assert summaries[90] == summaries[102] == summaries[170]


# ----------------------------------------------------------------------
# Rule 170 as triangle of equality pairs; local equivalences
# ----------------------------------------------------------------------
def test_rule170_equals_triangle_of_three_equality_pairs():
    triangle = rule170_triangle_expected()
    assert len(triangle.entries) == 8
    assert set(triangle.entries.values()) == {1}
    for key in triangle.entries:
        a_ab, a_ca, b_ab, b_bc, c_bc, c_ca = key
        assert a_ab == b_ab
        assert b_bc == c_bc
        assert c_ca == a_ca
    mapped = triangle_to_rule170(triangle)
    direct = graph_tensor(170, 3, 1)
    assert tensor_equal(mapped, direct)
    # Dense party array equality too.
    direct_parties = (("x0", "y0"), ("x1", "y1"), ("x2", "y2"))
    assert mapped.party_array(direct_parties) == direct.party_array(direct_parties)


def test_rule102_locally_equivalent_to_rule170_via_party_cnot():
    t102 = graph_tensor(102, 3, 1)
    t170 = graph_tensor(170, 3, 1)
    cnot_102 = apply_cnot_all_parties(t102, 3, rename_y_to_z=False)
    cnot_170 = apply_cnot_all_parties(t170, 3, rename_y_to_z=False)
    assert tensor_equal(cnot_102, t170)
    assert tensor_equal(cnot_170, t102)
    # Party-local dense array checks.
    parties = (("x0", "y0"), ("x1", "y1"), ("x2", "y2"))
    assert cnot_102.party_array(parties) == t170.party_array(parties)
    assert cnot_170.party_array(parties) == t102.party_array(parties)


def test_ghz4_and_triangle_rank_certificates():
    ghz4 = ghz4_tensor()
    triangle = rule170_triangle_expected()
    # Both have flattening rank 4 at t=1, matching the party-cut spectra.
    ghz4_cut = analyze_party_cut(ghz4, ghz4_parties()[0], ghz4_parties()[1] + ghz4_parties()[2])
    tri_cut = analyze_party_cut(
        triangle, triangle_parties()[0], triangle_parties()[1] + triangle_parties()[2]
    )
    assert ghz4_cut["rank"] == 4
    assert tri_cut["rank"] == 4
    # Rule 90 normal form: 4-term GHZ_4 decomposition, matching flattening bound.
    assert verify_three_party_decomposition(ghz4, ghz4_parties(), ghz4_rank4_terms())
    assert len(ghz4_rank4_terms()) == 4
    # Rule 102/170 normal form: Strassen's 7-term decomposition of M_2, verified exactly.
    terms = strassen_rank7_terms()
    assert len(terms) == 7
    assert verify_three_party_decomposition(triangle, triangle_parties(), terms)
    # All seven terms are nonzero rank-one factors.
    assert all(any(u) and any(v) and any(w) for u, v, w in terms)
    # The 4-term GHZ basis decomposition does not match the triangle tensor.
    assert not verify_three_party_decomposition(triangle, triangle_parties(), ghz4_rank4_terms())


def test_copy_tensor_fanout_rank_and_factorization():
    # COPY_k has rank 2 across every nontrivial bipartition.
    for k in (2, 3, 4):
        legs = tuple(f"c{i}" for i in range(k))
        tensor = copy_tensor(legs)
        assert len(tensor.entries) == 2
        assert tensor.entries[tuple([0] * k)] == 1
        assert tensor.entries[tuple([1] * k)] == 1
        for cut_size in range(1, k):
            left = legs[:cut_size]
            right = legs[cut_size:]
            rows = flatten_rows(tensor, left, right)
            row_keys, gram = gram_matrix_from_rows(rows)
            assert len(row_keys) == 2
            assert gram == [[1, 0], [0, 1]]
            assert exact_rank_rational(gram) == 2
            # Normalized squared Schmidt values are 1/2, 1/2.
            assert [Fraction(value, tensor.norm_squared()) for value in (1, 1)] == [
                Fraction(1, 2),
                Fraction(1, 2),
            ]
    # COPY_3 = E_{a,b} * E_{b,c} before tracing shared b.
    factored = multiply_tensors(copy_tensor(("a", "b")), copy_tensor(("b", "c")))
    assert tensor_equal(factored, copy_tensor(("a", "b", "c")))


# ----------------------------------------------------------------------
# Scaled output shifts, entropies, and party-cut spectra
# ----------------------------------------------------------------------
@pytest.mark.parametrize("t", [1, 2, 4])
def test_scaled_output_shift_and_entropy_exact(t):
    result = scaled_output_checks(t)
    assert result["n"] == 3 * t
    assert result["shift_ok"] is True
    assert result["formula_ok"] is True
    assert result["distinct90"] == 4 ** t
    assert result["distinct102"] == 4 ** t
    assert result["distinct170"] == 8 ** t
    assert result["uniform90"] is True
    assert result["uniform102"] is True
    assert result["uniform170"] is True
    # Exact integer entropies (uniform distributions on power-of-two supports).
    assert result["entropy90_bits"] == 2 * t
    assert result["entropy102_bits"] == 2 * t
    assert result["entropy170_bits"] == 3 * t
    assert isinstance(result["entropy90_bits"], int)
    assert isinstance(result["entropy102_bits"], int)
    assert isinstance(result["entropy170_bits"], int)
    assert result["image90_equals_even_parity"] is True
    assert result["image102_equals_even_parity"] is True
    # Distribution multiplicity check.
    dist90 = output_distribution(90, 3 * t, t)
    dist102 = output_distribution(102, 3 * t, t)
    dist170 = output_distribution(170, 3 * t, t)
    assert set(dist90.values()) == {2 ** t}
    assert set(dist102.values()) == {2 ** t}
    assert set(dist170.values()) == {1}


@pytest.mark.parametrize("t", [1, 2, 4])
def test_scaled_frobenius_shift_matrix_identities(t):
    checks = frobenius_matrix_checks(t)
    for key in (
        "M90_equals_Sminus_t_plus_St",
        "M102_equals_I_plus_St",
        "M170_equals_St",
        "M90_equals_St_M102",
        "S_order_divides_n",
        "direct_matches_matrix",
    ):
        assert checks[key] is True, key
    # Independent spot-check of S^(3t)=I and M90 = S^t M102 over GF(2).
    n = 3 * t
    assert gf2_power(gf2_shift(n, 1), n) == gf2_identity(n)
    assert gf2_matmul(gf2_shift(n, t), gf2_power(linear_rule_matrix(102, n), t)) == gf2_power(
        linear_rule_matrix(90, n), t
    )


@pytest.mark.parametrize("t", [1, 2, 4])
def test_scaled_party_cut_spectra_and_ranks_exact(t):
    for rule in (90, 102, 170):
        cuts = cached_party_cut_spectra(rule, t)
        tensor_norm_sq = 2 ** (3 * t)
        for cut_name in ("A|BC", "B|AC", "C|AB"):
            summary = cuts[cut_name]
            assert summary["dimension"] == 2 ** (2 * t)
            assert summary["flat_gram"] is True
            assert summary["rank"] == 4 ** t
            assert summary["rank"] == 2 ** (2 * t)
            assert summary["gram_scalar"] == 2 ** t
            assert summary["norm_squared"] == tensor_norm_sq
            assert summary["normalized_squared_schmidt_each"] == Fraction(1, 4 ** t)
            assert summary["entropy_bits"] == 2 * t
            # Normalized flat coefficients sum to one.
            assert (4 ** t) * summary["normalized_squared_schmidt_each"] == 1


def test_scaled_t2_gram_matrix_is_exact_scalar_identity():
    tensor = graph_tensor(90, 6, 2)
    cuts = party_cut_partitions(6, 2)
    left_legs, right_legs = cuts["A|BC"]
    summary = analyze_party_cut(tensor, left_legs, right_legs, include_gram=True)
    gram = summary["gram"]
    assert len(gram) == 16
    assert find_scalar_identity(gram) == 4
    assert is_scalar_identity(gram, 4)


def test_entropy_labels_exact_integer_vs_estimate():
    exact = entropy_bits_from_counts({"a": 4, "b": 4, "c": 4, "d": 4})
    assert exact == 2
    assert isinstance(exact, int)
    estimate = entropy_bits_from_counts({"a": 1, "b": 2})
    assert isinstance(estimate, float)
    assert estimate == pytest.approx(0.9182958340544896)


# ----------------------------------------------------------------------
# Temporal and spatial gluing vs direct simulation
# ----------------------------------------------------------------------
@pytest.mark.parametrize("rule", [90, 102, 170, 30])
@pytest.mark.parametrize("n", [3, 4])
def test_temporal_gluing_matches_two_step_direct_simulation(rule, n):
    direct = ordered_graph_tensor(rule, n, 2)
    glued = temporal_gluing_tensor(rule, n)
    assert tensor_equal(glued, direct)
    assert len(direct.entries) == 2 ** n


@pytest.mark.parametrize("rule", [90, 102, 170, 30])
@pytest.mark.parametrize("n", [3, 4])
def test_fanout_copy_tensor_network_matches_direct_simulation(rule, n):
    direct = ordered_graph_tensor(rule, n, 1)
    network = fanout_network_tensor(rule, n)
    assert tensor_equal(network, direct)
    assert len(direct.entries) == 2 ** n


@pytest.mark.parametrize("rule", [90, 102, 170, 30])
@pytest.mark.parametrize("split", [2, 3])
def test_spatial_block_gluing_matches_direct_simulation_ring6(rule, split):
    direct = ordered_graph_tensor(rule, 6, 1)
    glued = spatial_block_gluing_tensor(rule, 6, split)
    assert tensor_equal(glued, direct)


def test_spatial_block_gluing_ring5_matches_direct_simulation():
    for rule in (90, 170, 30):
        direct = ordered_graph_tensor(rule, 5, 1)
        glued = spatial_block_gluing_tensor(rule, 5, 2)
        assert tensor_equal(glued, direct)


# ----------------------------------------------------------------------
# Fixture consistency and supplied-seed cross-check
# ----------------------------------------------------------------------
def test_fixture_json_exists_and_matches_builder():
    assert FIXTURE_PATH.exists()
    loaded = json.loads(FIXTURE_PATH.read_text())
    assert loaded == build_fixture()
    assert loaded["conventions"]["rule_encoding"] == "f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1"
    assert loaded["conventions"]["hadamard_unnormalized"] == [[1, 1], [1, -1]]
    assert loaded["t1_calibration"]["party_dimension"] == 4
    assert loaded["t1_calibration"]["unnormalized_norm_squared"] == 8
    assert loaded["t1_calibration"]["rule90_scalar"] == 4
    assert loaded["t1_calibration"]["party_cuts_identical_across_90_102_170"] is True
    assert loaded["exact_tensor_ranks_t1"]["rule90_normal_form"]["exact_rank"] == 4
    assert loaded["exact_tensor_ranks_t1"]["rule102_normal_form"]["exact_rank"] == 7
    assert loaded["copy_tensor_checks"]["flattening_rank_any_nontrivial_cut"] == 2
    for t in (1, 2, 4):
        example = loaded["scaled"]["examples"][str(t)]
        assert example["party_cut_spectra"]["rank_each"] == 4 ** t
        assert example["party_cut_spectra"]["normalized_squared_schmidt_each"] == f"1/{4 ** t}"
        assert example["output_entropy_bits_90"] == 2 * t
        assert example["output_entropy_bits_102"] == 2 * t
        assert example["output_entropy_bits_170"] == 3 * t
        assert all(example["frobenius_checks"].values())


def test_seed_py_still_passes_unchanged():
    completed = subprocess.run(
        [sys.executable, str(ROOT / "seed.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert "All seed checks passed." in completed.stdout
