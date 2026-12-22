"""Tests for Round 6 lane 9: causal states vs minimal stochastic generators.

All decisions use exact `fractions.Fraction` computations.  Floating point is
checked only for fields explicitly named `*_rounded`.
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction as F
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.round6_causal_generator.analysis import (
    first_order_causal_analysis,
    generator_lower_bound,
    min_generator_bounds,
    pair_joint_matrix,
    reset_hmm_from_factorization,
    validate_stochastic_factorization,
)
from experiments.round6_causal_generator.checker import (
    build_report,
    verify_beliefs,
    verify_caveats,
    verify_equality,
    verify_round5b_witness,
    verify_uniform_family,
)
from experiments.round6_causal_generator.exact import (
    ceil_log2,
    entropy_bits_rounded,
    entropy_cmp,
    matrix_multiply,
    nonzero_minor_2x2,
    rank,
    stationary_distribution,
)
from experiments.round6_causal_generator.families import (
    expected_uniform_reset_P,
    round5b_reset_data,
    uniform_reset_family,
)
from experiments.round6_causal_generator.hmm import (
    EdgeHMM,
    causal_state_analysis,
    output_word_distribution,
    output_word_prob,
    processes_equal_all_horizons,
    reachable_beliefs,
    symbol_probabilities,
    validate_hmm,
)

FAMILY_DIR = ROOT / "experiments/round6_causal_generator"
RESULTS_PATH = FAMILY_DIR / "results.json"
MANIFEST_PATH = FAMILY_DIR / "manifest.json"


# ---------------------------------------------------------------------------
# Exact family identities, rank, stationarity, and factorization
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("q", [2, 3, 4, 5, 6, 7, 8, 12])
def test_uniform_family_exact_identities_and_rank_two(q):
    row = verify_uniform_family(q)
    assert row["all_checks_pass"] is True
    assert row["rank_P"] == 2
    assert row["rank_pair_matrix"] == 2
    assert row["distinct_rows"] == q
    assert row["causal_state_count"] == q
    assert row["min_generator_states"] == 2
    assert row["lower_bound_states"] == 2
    assert row["upper_bound_states"] == 2
    assert row["nonzero_2x2_minor"] is not None
    assert row["nonzero_2x2_minor"]["det"] != 0


def test_q3_family_explicit_transition_matrix_and_stationary_law():
    fam = uniform_reset_family(3)
    assert fam.m0 == (F(1, 6), F(1, 3), F(1, 2))
    assert fam.m1 == (F(1, 2), F(1, 3), F(1, 6))
    assert fam.posteriors == (
        (F(1, 4), F(3, 4)),
        (F(1, 2), F(1, 2)),
        (F(3, 4), F(1, 4)),
    )
    assert fam.P == (
        (F(5, 12), F(1, 3), F(1, 4)),
        (F(1, 3), F(1, 3), F(1, 3)),
        (F(1, 4), F(1, 3), F(5, 12)),
    )
    assert fam.stationary == (F(1, 3), F(1, 3), F(1, 3))
    assert stationary_distribution(fam.P) == [F(1, 3)] * 3
    assert all(sum(fam.P[i][j] for i in range(3)) == 1 for j in range(3))
    assert rank(fam.P) == 2
    # C_mu = log_2 3 > 1 bit = hidden entropy of the explicit 2-state HMM.
    assert entropy_cmp((F(1, 3),) * 3, (F(1, 2), F(1, 2))) == 1
    assert entropy_bits_rounded((F(1, 3),) * 3) == pytest.approx(
        1.584962500721156, abs=1e-12
    )


def test_closed_form_P_matches_explicit_VM_for_all_checked_q():
    for q in range(2, 13):
        fam = uniform_reset_family(q)
        assert [list(row) for row in fam.P] == expected_uniform_reset_P(q)
        assert matrix_multiply(fam.V, fam.M) == [list(row) for row in fam.P]
        assert validate_stochastic_factorization(fam.P, fam.V, fam.M) == 2
        assert all(0 < x < 1 for a in fam.V for x in a)  # interior posteriors
        assert all(x > 0 for row in fam.P for x in row)


def test_posterior_sum_identity_and_hidden_stationary_uniform():
    for q in range(2, 13):
        fam = uniform_reset_family(q)
        assert sum(a for a, _ in fam.posteriors) == F(q, 2)
        Q_hidden = matrix_multiply(fam.M, fam.V)
        assert stationary_distribution(Q_hidden) == [F(1, 2), F(1, 2)]
        # Hidden marginal is (1/2,1/2) at every time; entropy is exactly 1 bit.
        assert entropy_cmp((F(1, 2), F(1, 2)), (F(1, 2), F(1, 2))) == 0


def test_rank_lower_bound_and_stochastic_factorization_upper_bound():
    for q in (2, 3, 4, 7, 12):
        fam = uniform_reset_family(q)
        lb = generator_lower_bound(fam.P, fam.stationary)
        assert lb["pair_matrix_rank"] == 2
        assert lb["transition_matrix_rank"] == 2
        assert lb["lower_bound_states"] == 2
        assert rank(pair_joint_matrix(fam.P, fam.stationary)) == 2
        bounds = min_generator_bounds(
            fam.P, fam.stationary, factorization=(fam.V, fam.M)
        )
        assert bounds["exact_min_states"] == 2
        # Without a factorization the generic q-state upper bound is valid.
        generic = min_generator_bounds(fam.P, fam.stationary)
        assert generic["lower_bound_states"] == 2
        assert generic["upper_bound_states"] == q


def test_reset_hmm_from_factorization_generates_pair_law():
    for q in (2, 3, 4, 5):
        fam = uniform_reset_family(q)
        hmm = reset_hmm_from_factorization(
            f"factor_q{q}", fam.P, fam.stationary, fam.V, fam.M
        )
        validate_hmm(hmm)
        assert hmm.n_states == 2
        assert hmm.initial == (F(1, 2), F(1, 2))
        for o in fam.symbols:
            for op in fam.symbols:
                assert output_word_prob(hmm, (o, op)) == (
                    fam.stationary[o] * fam.P[o][op]
                )


# ---------------------------------------------------------------------------
# Unbounded separation and entropy ordering
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("q", [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
def test_causal_count_and_c_mu_separate_from_two_state_generator(q):
    fam = uniform_reset_family(q)
    causal = first_order_causal_analysis(fam.P, fam.stationary)
    assert causal["causal_state_count"] == q
    assert causal["class_masses"] == tuple(F(1, q) for _ in range(q))
    bounds = min_generator_bounds(fam.P, fam.stationary, factorization=(fam.V, fam.M))
    assert bounds["exact_min_states"] == 2
    cmp_value = entropy_cmp(
        tuple(F(1, q) for _ in range(q)), (F(1, 2), F(1, 2))
    )
    assert cmp_value == (0 if q == 2 else 1)
    # Persistent-bit units: causal ceil(log2 q) vs generator ceil(log2 2)=1.
    assert ceil_log2(q) == (q - 1).bit_length()
    assert ceil_log2(2) == 1
    if q >= 3:
        assert ceil_log2(q) >= 2
        assert q - 2 >= 1
        assert F(q, 2) > 1


def test_unbounded_family_report_contains_monotone_separation_table():
    report = build_report(max_q=12, belief_q_max=6, equality_q=(3, 4))
    assert report["summary"]["all_family_checks_pass"] is True
    rows = {r["q"]: r for r in report["family_rows"]}
    assert sorted(rows) == list(range(2, 13))
    for q in range(3, 13):
        assert rows[q]["min_generator_states"] == 2
        assert rows[q]["causal_state_count"] == q
        assert rows[q]["entropy_cmp_c_mu_vs_hidden_2state"] == 1
        assert rows[q]["causal_persistent_bits"] == ceil_log2(q)
        assert rows[q]["generator_persistent_bits"] == 1
    assert rows[2]["entropy_cmp_c_mu_vs_hidden_2state"] == 0
    # Display-only values: log2(q) increases and crosses 1 bit at q=3.
    assert rows[3]["c_mu_bits_rounded"] == pytest.approx(1.5849625007, abs=1e-9)
    assert rows[4]["c_mu_bits_rounded"] == pytest.approx(2.0, abs=1e-12)
    assert rows[8]["c_mu_bits_rounded"] == pytest.approx(3.0, abs=1e-12)


# ---------------------------------------------------------------------------
# Exact all-horizon equality and finite-prefix cross-checks
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("q", [3, 4, 5])
def test_reset_hmm_and_observed_chain_equal_for_all_finite_words(q):
    fam = uniform_reset_family(q)
    equal, span_dim = processes_equal_all_horizons(
        fam.reset_hmm,
        fam.reset_hmm.initial,
        fam.observed_chain_hmm,
        fam.stationary,
    )
    assert equal is True
    assert span_dim >= 1
    # Finite-prefix distributions agree too (corroboration, not the proof).
    for length in (1, 2, 3):
        d1 = output_word_distribution(fam.reset_hmm, length)
        d2 = output_word_distribution(fam.observed_chain_hmm, length)
        assert d1 == d2


def test_equality_certificate_and_finite_prefix_report():
    row = verify_equality(3, max_length=3)
    assert row["all_horizon_equal"] is True
    assert row["finite_prefix_mismatches"] == 0
    assert row["observable_span_dim_disjoint_union"] == 3


# ---------------------------------------------------------------------------
# Belief sets, transient initial prior, stationary/initial-support caveats
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("q", [2, 3, 4, 5, 6, 7, 8])
def test_belief_reachability_parity_and_recurrent_causal_states(q):
    fam = uniform_reset_family(q)
    analysis = causal_state_analysis(fam.reset_hmm)
    expected_reachable = q + (1 if q % 2 == 0 else 0)
    assert analysis["reachable_belief_count"] == expected_reachable
    assert analysis["recurrent_belief_count"] == q
    assert analysis["causal_state_count"] == q
    assert sorted(analysis["class_masses"]) == [F(1, q)] * q
    prior = (F(1, 2), F(1, 2))
    assert prior in analysis["reachable_beliefs"]
    weight = analysis["stationary_belief_weights"][
        analysis["reachable_beliefs"].index(prior)
    ]
    if q % 2 == 1:
        assert weight == F(1, q)
        assert prior == fam.posteriors[(q - 1) // 2]
    else:
        assert weight == 0
        assert prior not in fam.posteriors


def test_delta0_initial_is_not_stationary_and_adds_transient_belief():
    fam = uniform_reset_family(3)
    delta0 = (F(1), F(0))
    marg = symbol_probabilities(fam.reset_hmm, delta0)
    assert tuple(marg[o] for o in fam.symbols) == fam.m0 != fam.stationary
    reachable = reachable_beliefs(fam.reset_hmm, initial=delta0)
    assert len(reachable) == 4  # delta0 plus the three reset beliefs
    analysis = causal_state_analysis(fam.reset_hmm, initial=delta0)
    assert analysis["recurrent_belief_count"] == 3
    assert analysis["causal_state_count"] == 3


def test_positive_support_assumption_is_enforced():
    P = ((F(1, 2), F(1, 2)), (F(1, 2), F(1, 2)))
    with pytest.raises(ValueError):
        first_order_causal_analysis(P, (F(1), F(0)))


def test_one_state_iid_matches_length_one_but_not_length_two():
    fam = uniform_reset_family(3)
    iid = EdgeHMM(
        name="iid_q3",
        n_states=1,
        symbols=fam.symbols,
        kernels={o: ((F(1, 3),),) for o in fam.symbols},
        initial=(F(1),),
    )
    validate_hmm(iid)
    for o in fam.symbols:
        assert output_word_prob(iid, (o,)) == output_word_prob(fam.reset_hmm, (o,))
    assert output_word_prob(iid, (0, 0)) == F(1, 9)
    assert output_word_prob(fam.reset_hmm, (0, 0)) == F(5, 36)
    assert output_word_prob(iid, (0, 0)) != output_word_prob(fam.reset_hmm, (0, 0))
    # Pair-matrix rank rules out any 1-state edge-HMM generator.
    assert rank(pair_joint_matrix(fam.P, fam.stationary)) == 2


def test_state_labelled_chain_caveat_and_trivial_factorization():
    fam = uniform_reset_family(3)
    # Deterministic state labels: at least 3 states for 3 observed symbols.
    assert fam.observed_chain_hmm.n_states == 3
    assert fam.reset_hmm.n_states == 2
    # Trivial stochastic factorization P = I_3 P gives the 3-state observed chain.
    identity = tuple(
        tuple(F(1) if i == j else F(0) for j in range(3)) for i in range(3)
    )
    assert validate_stochastic_factorization(fam.P, identity, fam.P) == 3
    hmm = reset_hmm_from_factorization(
        "trivial_q3", fam.P, fam.stationary, identity, fam.P
    )
    validate_hmm(hmm)
    assert hmm.n_states == 3
    for o in fam.symbols:
        for op in fam.symbols:
            assert output_word_prob(hmm, (o, op)) == (
                fam.stationary[o] * fam.P[o][op]
            )


# ---------------------------------------------------------------------------
# Round 5B 2-vs-3 witness rechecked and opposite entropy ordering
# ---------------------------------------------------------------------------

def test_round5b_2_vs_3_witness_rechecked_with_rank_bound():
    rep = verify_round5b_witness()
    assert rep["all_checks_pass"] is True
    assert rep["causal_state_count"] == 3
    assert rep["min_generator_states"] == 2
    assert rep["pair_matrix_rank"] == 2
    assert rep["generic_reachable_belief_count"] == 4
    assert rep["generic_recurrent_belief_count"] == 3
    assert rep["entropy_cmp_c_mu_vs_hidden_2state"] == -1
    assert rep["c_mu_bits_rounded"] == pytest.approx(0.6627682043, abs=1e-9)
    assert rep["hidden_entropy_bits_rounded"] == pytest.approx(
        0.9995708393, abs=1e-9
    )
    assert rep["all_horizon_equal"] is True
    w = rep["non_iid_pair_witness"]
    assert F(w["word_probability"]) == F(17, 400)
    assert F(w["marginal_product"]) == F(359, 8200)
    assert F(w["word_probability"]) != F(w["marginal_product"])


def test_two_2_vs_3_witnesses_have_opposite_c_mu_vs_hidden_entropy_order():
    uniform3 = uniform_reset_family(3)
    r5b = round5b_reset_data()
    # Uniform q=3: C_mu = log2 3 > 1 = hidden entropy.
    assert entropy_cmp((F(1, 3),) * 3, (F(1, 2), F(1, 2))) == 1
    # Round 5B skew q=3: C_mu = 0.662768... < 0.999571... = hidden entropy.
    assert entropy_cmp(r5b["stationary"], r5b["hidden_stationary"]) == -1
    # And its C_mu is strictly below the uniform family's C_mu.
    assert entropy_cmp(r5b["stationary"], (F(1, 3),) * 3) == -1
    assert min_generator_bounds(
        r5b["P"],
        r5b["stationary"],
        factorization=(r5b["V"], r5b["M"]),
    )["exact_min_states"] == 2
    assert first_order_causal_analysis(
        r5b["P"], r5b["stationary"]
    )["causal_state_count"] == 3
    assert min_generator_bounds(
        uniform3.P, uniform3.stationary, factorization=(uniform3.V, uniform3.M)
    )["exact_min_states"] == 2
    assert first_order_causal_analysis(
        uniform3.P, uniform3.stationary
    )["causal_state_count"] == 3


# ---------------------------------------------------------------------------
# Persisted exact results / manifest
# ---------------------------------------------------------------------------

def test_results_and_manifest_are_consistent_and_all_checks_pass():
    assert RESULTS_PATH.exists() and MANIFEST_PATH.exists()
    payload = RESULTS_PATH.read_text()
    results = json.loads(payload)
    manifest = json.loads(MANIFEST_PATH.read_text())
    assert hashlib.sha256(payload.encode("utf-8")).hexdigest() == manifest["results_sha256"]
    assert manifest["lane"] == "9-causal-generator"
    assert manifest["round"] == 6
    assert results["summary"]["all_family_checks_pass"] is True
    assert results["summary"]["all_belief_checks_pass"] is True
    assert results["summary"]["all_equality_certificates_pass"] is True
    assert results["summary"]["all_entropy_monotonicity_exact_pass"] is True
    assert results["summary"]["round5b_checks_pass"] is True
    assert len(results["family_rows"]) == manifest["max_q"] - 1
    assert results["round5b_2_vs_3_witness"]["causal_state_count"] == 3
    assert results["round5b_2_vs_3_witness"]["min_generator_states"] == 2
    assert results["family_rows"][1]["causal_state_count"] == 3
    assert results["family_rows"][1]["min_generator_states"] == 2
