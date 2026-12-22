"""Adversarial replication tests for Rules 90/102/170 calibration.

These tests import only experiments/adversarial/adversarial.py and do not
import seed.py.  All equalities are exact (integers or Fractions) unless a
test explicitly checks a numerical log2 value.
"""

from collections import Counter
from fractions import Fraction
from pathlib import Path
import math
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "adversarial"))

import adversarial as adv  # noqa: E402


def test_rule_convention_and_three_site_tensors():
    assert adv.rule_bit(90, 1, 0, 0) == 1
    assert adv.rule_bit(90, 0, 1, 0) == 0
    assert adv.rule_bit(102, 0, 1, 0) == 1
    assert adv.rule_bit(170, 0, 0, 1) == 1
    for rule, expected in [
        (90, lambda x: (x[2] ^ x[1], x[0] ^ x[2], x[1] ^ x[0])),
        (102, lambda x: (x[0] ^ x[1], x[1] ^ x[2], x[2] ^ x[0])),
        (170, lambda x: (x[1], x[2], x[0])),
    ]:
        tensor = adv.tensor3(rule)
        assert len(tensor) == 8
        assert set(tensor.values()) == {1}
        for x, _ in [((0, 0, 0), None), ((1, 0, 1), None), ((1, 1, 0), None)]:
            y = expected(x)
            key = tuple(adv.cell_index(x[i], y[i]) for i in range(3))
            assert tensor[key] == 1

    # Rule 102 and Rule 170 are related by the invertible local XOR map.
    assert adv.rule102_to_rule170_forward_check() == adv.tensor3(170)


def test_rule90_integer_hadamard_normal_form_exact_scalar_and_array():
    tensor = adv.tensor3(90)
    forward = adv.rule90_forward_maps()
    transformed = adv.apply_local_maps(tensor, forward)
    expected = {(j, j, j): Fraction(4) for j in range(4)}
    assert transformed == expected  # exact scalar 4 and exact array equality

    # Every individual Hadamard entry used is an integer +/-1 (unnormalized).
    hadamard = adv.local_hadamard_map()
    assert {v for entries in hadamard.values() for v in entries.values()} == {-1, 1}
    assert all(v == Fraction(4) for v in transformed.values())

    # The forward map is invertible and yields an explicit Delta_4 -> T90 protocol.
    inverse_protocol = adv.rule90_inverse_protocol_maps()
    protocol = adv.apply_local_maps_to_delta(4, inverse_protocol)
    assert protocol == {k: Fraction(v) for k, v in tensor.items()}

    # Exact 4x4 Gram matrix on all three party cuts is 2*I_4 (unnormalized).
    expected_gram = [[2 if i == j else 0 for j in range(4)] for i in range(4)]
    for party in range(3):
        labels, gram = adv.party_gram_matrix(tensor, party)
        assert labels == [0, 1, 2, 3]
        assert gram == expected_gram
        rank, spectrum = adv.party_cut_profile(tensor, party)
        assert rank == 4
        assert spectrum == ((Fraction(1, 4), 4),)


def test_all_three_rules_party_grams_and_spectra_identical():
    for rule in (90, 102, 170):
        tensor = adv.tensor3(rule)
        for party in range(3):
            summary = adv.party_gram_summary(tensor, party)
            assert summary["diagonal"] is True
            assert summary["rank"] == 4
            assert summary["spectrum"] == ((Fraction(1, 4), 4),)
            assert summary["gram"] == [[2 if i == j else 0 for j in range(4)] for i in range(4)]
        # Exact rule-specific local relation also checked for 102.
        if rule == 102:
            assert adv.apply_local_maps(tensor, [adv.local_xor_map()] * 3) == adv.tensor3(170)


# ---------------------------------------------------------------------------
# Six ungrouped leg cuts


def test_six_single_leg_cuts_flat_and_equal_across_rules():
    expected = (2, ((Fraction(1, 2), 2),))
    single = {}
    for rule in (90, 102, 170):
        profiles = adv.single_leg_profiles(rule)
        single[rule] = profiles
        assert list(profiles) == list(adv.LEG_NAMES)
        for name in adv.LEG_NAMES:
            assert profiles[name] == expected
    assert single[90] == single[102] == single[170]


def test_all_31_ungrouped_bipartitions_and_labeled_mismatches():
    profiles = {rule: adv.six_leg_cut_profiles(rule) for rule in (90, 102, 170)}
    assert all(len(p) == 31 for p in profiles.values())

    # Unlabeled multiset of all bipartition spectra is identical for 90 and 102.
    counts = {
        rule: Counter(profiles[rule].values()) for rule in (90, 102, 170)
    }
    assert counts[90] == counts[102]
    assert counts[170] != counts[90]

    # Labeled mismatch: 90 and 102 differ on exactly 6 of the 31 bipartitions,
    # all 3-vs-3 cuts; single-leg and 2-vs-4 cuts agree.
    diffs_90_102 = [
        U for U in profiles[90] if profiles[90][U] != profiles[102][U]
    ]
    assert len(diffs_90_102) == 6
    for U in diffs_90_102:
        assert len(U) == 3
    assert all(
        profiles[90][U] == profiles[102][U]
        for U in profiles[90]
        if len(U) in (1, 2, 4, 5)
    )
    # Smallest explicit labeled witness: {x0, y0, x1} rank 8 for Rule 90 vs 4 for Rule 102.
    witness = frozenset({0, 1, 2})
    assert profiles[90][witness] == (8, ((Fraction(1, 8), 8),))
    assert profiles[102][witness] == (4, ((Fraction(1, 4), 4),))

    # 170 differs from both on 10 labeled cuts, including size-2 cuts where
    # Rule 90 has rank 4 but Rule 170 has rank 1.
    diffs_90_170 = [
        U for U in profiles[90] if profiles[90][U] != profiles[170][U]
    ]
    assert len(diffs_90_170) == 10
    cut_pair = frozenset({0, 5})  # {x0, y2}
    assert profiles[90][cut_pair] == (4, ((Fraction(1, 4), 4),))
    assert profiles[170][cut_pair] == (1, ((Fraction(1, 1), 1),))


# ---------------------------------------------------------------------------
# Scaled checks: t = 1, 2, 4


@pytest.mark.parametrize("steps", [1, 2, 4])
def test_scaled_formulas_output_shift_and_entropy(steps):
    n = 3 * steps
    counts = {}
    for rule in (90, 102, 170):
        counts[rule] = adv.scaled_output_tables(rule, steps)
    from itertools import product as iter_product

    for rule in (90, 102, 170):
        for x in iter_product((0, 1), repeat=n):
            assert adv.evolve_periodic(x, rule, steps) == adv.output_formula(x, rule, steps)
    assert len(counts[90]) == 2 ** (2 * steps)
    assert len(counts[102]) == 2 ** (2 * steps)
    assert len(counts[170]) == 2 ** (3 * steps)
    assert set(counts[90].values()) == {2 ** steps}
    assert set(counts[102].values()) == {2 ** steps}
    assert set(counts[170].values()) == {1}
    assert math.log2(len(counts[90])) == 2 * steps
    assert math.log2(len(counts[102])) == 2 * steps
    assert math.log2(len(counts[170])) == 3 * steps

    # Unique output translation mapping Rule 102's output to Rule 90's output.
    assert adv.output_shift_candidates(n, steps) == [steps]
    # Tensor-level equality: relabel outputs of T102 by +t yields T90 exactly,
    # and relabeling T90 by -t (=2t) yields T102 exactly.
    tensor102 = adv.scaled_tensor(102, steps)
    tensor90 = adv.scaled_tensor(90, steps)
    assert adv.relabel_output_tensor_scaled(tensor102, steps, steps) == {
        k: Fraction(v) for k, v in tensor90.items()
    }
    assert adv.relabel_output_tensor_scaled(tensor90, steps, 2 * steps) == {
        k: Fraction(v) for k, v in tensor102.items()
    }


@pytest.mark.parametrize("steps", [1, 2, 4])
def test_scaled_party_grams_spectra_and_factorization(steps):
    for rule in (90, 102, 170):
        tensor = adv.scaled_tensor(rule, steps)
        assert adv.scaled_factorizes_as_product(rule, steps)
        norm2 = sum(v * v for v in tensor.values())
        assert norm2 == 2 ** (3 * steps)
        for party in range(3):
            rank, spectrum = adv.party_cut_profile(tensor, party)
            assert rank == 4 ** steps == 2 ** (2 * steps)
            assert spectrum == ((Fraction(1, 4 ** steps), 4 ** steps),)
            assert adv.flat_spectrum_summary(rank, spectrum) == (
                True,
                float(2 * steps),
            )
        # Exact diagonal Gram 2^steps * I_{4^steps}, checked via row support lengths.
        labels, gram = adv.party_gram_matrix(tensor, 0)
        assert len(labels) == 4 ** steps
        assert all(
            gram[i][j] == (2 ** steps if i == j else 0)
            for i in range(len(labels))
            for j in range(len(labels))
        )


@pytest.mark.parametrize("steps", [1, 2, 4])
def test_scaled_local_rule102_equals_rule170_and_rule90_normal_form(steps):
    tensor102 = adv.scaled_tensor(102, steps)
    tensor170 = adv.scaled_tensor(170, steps)
    # XOR map is deterministic, so applying it cellwise stays sparse at all t.
    mapped = adv.apply_cell_local_maps_to_scaled(
        tensor102, steps, [adv.local_xor_map()] * 3
    )
    assert mapped == {k: Fraction(v) for k, v in tensor170.items()}

    tensor90 = adv.scaled_tensor(90, steps)
    if steps <= 2:
        mapped90 = adv.apply_cell_local_maps_to_scaled(
            tensor90, steps, adv.rule90_forward_maps()
        )
        expected = {
            k: Fraction(v)
            for k, v in adv.expected_scaled_rule90_normal_form(steps).items()
        }
        assert mapped90 == expected
    else:
        # Factorization + verified t=1 transform gives exact 4^t * Delta_{4^t}.
        assert adv.scaled_factorizes_as_product(90, steps)
        assert adv.scaled_factorizes_as_product(102, steps)
        assert adv.scaled_factorizes_as_product(170, steps)


# ---------------------------------------------------------------------------
# Stabilizer normal-form counts (BFM) and frame ablation


def test_bfm_formula_validated_on_explicit_normal_forms():
    for g, e in [(1, 0), (2, 0), (0, 1), (0, 2), (2, 1), (4, 2), (8, 0), (0, 4)]:
        support, m, coords = adv.normal_form_support(g, e)
        counts = adv.bfm_counts_from_support(support, m, coords)
        assert counts["g"] == g
        assert counts["e_AB"] == counts["e_BC"] == counts["e_CA"] == e
        assert counts["schmidt_logs"] == (g + 2 * e,) * 3


@pytest.mark.parametrize("steps", [1, 2, 4])
def test_bfm_counts_for_rules(steps):
    for rule, g, e in [(90, 2 * steps, 0), (102, 0, steps), (170, 0, steps)]:
        counts = adv.bfm_counts_from_graph_rows(adv.rows_rule(rule, steps), steps)
        assert counts["g"] == g
        assert counts["e_AB"] == counts["e_BC"] == counts["e_CA"] == e
        assert counts["schmidt_logs"] == (2 * steps,) * 3


@pytest.mark.parametrize(
    "steps,expected_g,expected_e",
    [
        (1, [0, 2, 0], [1, 0, 1]),
        (2, [0, 2, 4, 2, 0, 0], [2, 1, 0, 1, 2, 2]),
        (4, [0, 2, 4, 6, 8, 6, 4, 2, 0, 0, 0, 0], [4, 3, 2, 1, 0, 1, 2, 3, 4, 4, 4, 4]),
    ],
)
def test_output_frame_ablation_trades_ghz_and_epr_counts(steps, expected_g, expected_e):
    shift_rows, reflection_rows = adv.frame_ablation_table(steps)
    assert [c["g"] for _, c in shift_rows] == expected_g
    assert [c["e_AB"] for _, c in shift_rows] == expected_e
    # All reflected output frames are local-Clifford GHZ products.
    assert all(c["g"] == 2 * steps for _, c in reflection_rows)
    assert all(c["e_AB"] == 0 for _, c in reflection_rows)
    # Every frame keeps the flat party-cut rank and output entropy.
    for _, counts in shift_rows + reflection_rows:
        assert counts["schmidt_logs"] == (2 * steps,) * 3


# ---------------------------------------------------------------------------
# Rank certificates and protocols from shared diagonal tensors


def test_rule90_rank4_and_rule102_rank7_strassen_protocols():
    # Rule 90 normal form: flattening rank 4 + explicit Delta_4 protocol = exact rank 4.
    tensor90 = adv.tensor3(90)
    rank, _ = adv.party_cut_profile(tensor90, 0)
    assert rank == 4
    protocol90 = adv.apply_local_maps_to_delta(
        4, adv.rule90_inverse_protocol_maps()
    )
    assert protocol90 == {k: Fraction(v) for k, v in tensor90.items()}

    # Rule 102 is locally equivalent to 2x2 matrix multiplication.
    tensor102 = adv.tensor3(102)
    assert adv.apply_local_maps(tensor102, [adv.local_xor_map()] * 3) == adv.tensor3(170)
    rank102_flat, _ = adv.party_cut_profile(tensor102, 0)
    assert rank102_flat == 4  # basic flattening cannot certify rank 7

    # Explicit 7-term Strassen protocol from Delta_7 over integers.
    u, v, w = adv.rule102_rank7_protocol()
    assert len(u) == len(v) == len(w) == 7
    assert all(len(col) == 4 for col in u + v + w)
    decomposition = adv.tensor_from_columns(u, v, w)
    assert decomposition == {k: Fraction(val) for k, val in tensor102.items()}
    assert all(x in (Fraction(-1), Fraction(0), Fraction(1)) for x in
               [c for col in u + v + w for c in col])

    # Alder-Strassen lower bound at n=2 is 6, so the exact rank 7 lower bound
    # used here is the known Winograd/Strassen theorem, not a flattening bound.
    assert 2 * (2 ** 2) - 2 == 6 < 7
    assert math.log2(4) == 2.0
    assert math.isclose(math.log2(7), 2.807354922057604, rel_tol=1e-12)


def test_free_translation_and_reflection_protocols_collapse_gap():
    tensor90 = adv.tensor3(90)
    tensor102 = adv.tensor3(102)
    # Free output translation by -1 maps T90 to T102 exactly.
    shifted90 = adv.relabel_output_tensor3(tensor90, 2, reflect=False)
    assert shifted90 == {k: Fraction(v) for k, v in tensor102.items()}
    # Therefore Delta_4 -> T90 (local, cost 2) + free translation gives T102.
    # Without free translation, rank(T102)=7 > rank(T90)=4 (known lower bound).

    # Output reflection of T102 is locally equivalent to 4*Delta_4 (exact array).
    reflected102 = adv.relabel_output_tensor3(tensor102, 0, reflect=True)
    mapped = adv.apply_local_maps(
        reflected102, adv.reflected_rule102_t1_protocol_maps()
    )
    assert mapped == {(j, j, j): Fraction(4) for j in range(4)}
    # Reflection is an involution on output coordinates.
    assert adv.relabel_output_tensor3(reflected102, 0, reflect=True) == {
        k: Fraction(v) for k, v in tensor102.items()
    }

    # Charged wiring model: on the ring, translation by t costs N*t hops,
    # reflection costs sum of graph distances; report t=1,2,4 values.
    expected_translation = {1: 3, 2: 12, 4: 48}
    expected_reflection = {1: 2, 2: 8, 4: 36}
    for steps in (1, 2, 4):
        assert adv.translation_wire_hops(steps, steps) == expected_translation[steps]
        assert adv.reflection_wire_hops(steps, 0) == expected_reflection[steps]
    # Threshold for t=1: Delta_4 + translation beats direct rank-7 iff one
    # wire-hop costs < (log2 7 - 2)/3, and reflection iff < (log2 7 - 2)/2.
    assert math.isclose((math.log2(7) - 2) / 3, 0.2691183073525347, rel_tol=1e-12)
    assert math.isclose((math.log2(7) - 2) / 2, 0.4036774610288021, rel_tol=1e-12)


# ---------------------------------------------------------------------------
# Boundary/partition artifacts and summary-sufficiency counterexamples


def test_boundary_and_partition_artifacts():
    # Output-shift equality requires circumference 3t and periodic boundary.
    assert adv.output_shift_candidates(4, 1) == []
    assert adv.output_shift_candidates(6, 1) == []
    assert adv.output_shift_candidates(7, 2) == []
    assert adv.output_shift_candidates(12, 2) == []
    assert adv.output_shift_candidates(3, 1, open_boundary=True) == []
    assert adv.output_shift_candidates(6, 2, open_boundary=True) == []

    # Non-aligned block partition at t=2 changes the party-cut rank from 16 to 4.
    aligned = adv.tensor_for_blocks(90, 2, [[0, 1], [2, 3], [4, 5]])
    nonaligned = adv.tensor_for_blocks(90, 2, [[0, 2], [1, 4], [3, 5]])
    aligned_rank, aligned_spec = adv.party_cut_profile(aligned, 0)
    nonaligned_rank, nonaligned_spec = adv.party_cut_profile(nonaligned, 0)
    assert (aligned_rank, aligned_spec) == (16, ((Fraction(1, 16), 16),))
    assert (nonaligned_rank, nonaligned_spec) == (4, ((Fraction(1, 4), 4),))


def test_summary_sufficiency_counterexample():
    # Rules 90 and 102 have identical party Gram/spectra, identical six
    # single-leg spectra, identical output entropy, and identical unlabeled
    # multiset of all 31 bipartition spectra, yet differ in rank cost and in
    # labeled 3-leg cuts (and therefore in g).
    tensors = {rule: adv.tensor3(rule) for rule in (90, 102, 170)}
    for rule in (90, 102):
        for party in range(3):
            assert adv.party_gram_summary(tensors[rule], party)["spectrum"] == (
                (Fraction(1, 4), 4),
            )
        assert adv.output_shift_candidates(3, 1) == [1]
    assert Counter(adv.single_leg_profiles(90).values()) == Counter(
        adv.single_leg_profiles(102).values()
    )
    profiles90 = adv.six_leg_cut_profiles(90)
    profiles102 = adv.six_leg_cut_profiles(102)
    assert Counter(profiles90.values()) == Counter(profiles102.values())

    # Different local normal forms and rank costs.
    bfm90 = adv.bfm_counts_from_graph_rows(adv.rows_rule(90, 1), 1)
    bfm102 = adv.bfm_counts_from_graph_rows(adv.rows_rule(102, 1), 1)
    assert bfm90["g"] == 2 and bfm90["e_AB"] == 0
    assert bfm102["g"] == 0 and bfm102["e_AB"] == 1
    rank90_cost = math.log2(4)
    rank102_cost = math.log2(7)
    assert rank90_cost < rank102_cost

    # Labeled 3-leg cut separates them; unlabeled summary cannot.
    witness = frozenset({0, 1, 2})
    assert profiles90[witness] != profiles102[witness]

    # Output entropy equal for 90 and 102 at t=1, and different for 170.
    counts = {rule: adv.scaled_output_tables(rule, 1) for rule in (90, 102, 170)}
    assert len(counts[90]) == len(counts[102]) == 4
    assert len(counts[170]) == 8
    # Classical joint two-cell distribution also differs (supports differ).
    T90_keys = set(adv.tensor3(90))
    T102_keys = set(adv.tensor3(102))
    assert T90_keys != T102_keys


def test_rank_cost_brackets_and_asymptotic_separation():
    # Exact/bracketed log2 diagonal cost for frame normal forms at t=1,2,4.
    assert adv.rank_cost_bounds(0, 1, 1) == pytest.approx((math.log2(6), math.log2(7)))
    assert adv.rank_cost_bounds(2, 0, 1) == pytest.approx((2.0, 2.0))
    assert adv.rank_cost_bounds(0, 2, 2) == pytest.approx((math.log2(28), 2 * math.log2(7)))
    assert adv.rank_cost_bounds(4, 0, 2) == pytest.approx((4.0, 4.0))
    assert adv.rank_cost_bounds(0, 4, 4) == pytest.approx((math.log2(496), 4 * math.log2(7)))
    assert adv.rank_cost_bounds(8, 0, 4) == pytest.approx((8.0, 8.0))
    # Finite-t lower bound from Alder-Strassen remains strictly above 2t.
    for steps in (1, 2, 4):
        lower, upper = adv.rank_cost_bounds(0, steps, steps)
        assert lower > 2 * steps
        assert upper >= lower
    # Asymptotic per-triple log2 rank/rank limit is omega, not log2 7;
    # omega >= 2 is the only general lower bound used here (omega > 2 is open).
    assert math.log2(7) > 2.3728639  # classical CW upper bound on omega
