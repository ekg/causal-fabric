"""Tests for Round 5B lane 6: causal states, statistical complexity, and
stochastic contextual realization.

All assertions use exact rational computations except explicitly named
`*_rounded` display checks.  Independent brute-force checks live in
`experiments/r5b_causal_stochastic/checker.py`.
"""

from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.r5b_causal_stochastic import fixtures as fx
from experiments.r5b_causal_stochastic import markov
from experiments.r5b_causal_stochastic.checker import (
    brute_force_bisimulation_partitions,
    exhaustive_small_scan,
    history_markov_check,
)
from experiments.r5b_causal_stochastic.exact_rational import (
    entropy_bits_rounded,
    entropy_cmp,
    entropy_sum_bits_rounded,
    entropy_sum_cmp,
    stationary_distribution,
)
from experiments.r5b_causal_stochastic.hmm import (
    beliefs_future_equivalent,
    causal_states_analysis,
    conditional_symbol_distribution,
    future_observable_basis,
    iid_violation,
    output_word_distribution,
    processes_equal_all_horizons,
    stationary_hidden_distribution,
    validate_hmm,
)

RESULTS_PATH = ROOT / "experiments/r5b_causal_stochastic/results.json"
MANIFEST_PATH = ROOT / "experiments/r5b_causal_stochastic/manifest.json"
CLAIMS_PATH = ROOT / "experiments/r5b_causal_stochastic/claims.tsv"
NOTES_PATH = ROOT / "experiments/r5b_causal_stochastic/notes.md"


@pytest.fixture(scope="module")
def reset_analysis():
    hmm = fx.reset_hmm()
    validate_hmm(hmm)
    return hmm, causal_states_analysis(hmm)


# ---------------------------------------------------------------------------
# Exact entropy comparisons
# ---------------------------------------------------------------------------

def test_exact_entropy_comparison_dyadic_nondyadic_and_weighted():
    half = (F(1, 2), F(1, 2))
    third = (F(1, 3), F(1, 3), F(1, 3))
    quarter = (F(1, 4),) * 4
    # H(1/2,1/2)=1 < H(1/3,1/3,1/3)=log2 3 < H(1/4 x4)=2, exactly decided.
    assert entropy_cmp(half, quarter) == -1
    assert entropy_cmp(third, half) == 1
    assert entropy_cmp(third, quarter) == -1
    # Permutations have equal entropy.
    assert entropy_cmp((F(2, 5), F(3, 5)), (F(3, 5), F(2, 5))) == 0
    # Known rounded values (display only).
    assert entropy_bits_rounded(half) == pytest.approx(1.0, abs=1e-12)
    assert entropy_bits_rounded(quarter) == pytest.approx(2.0, abs=1e-12)
    # Weighted conditional-entropy comparison: half weight at 1 bit = 0.5 < 1.
    assert entropy_sum_cmp([(F(1, 2), half)], [(F(1), half)]) == -1
    assert entropy_sum_cmp([(F(1, 2), half)], [(F(1, 2), half)]) == 0
    # Strict concavity for a mixture of distinct distributions with equal entropy:
    # H(1/2 p + 1/2 q) > 1 when p=(1,0), q=(0,1).
    mixture = (F(1, 2), F(1, 2))
    assert entropy_sum_cmp(
        [(F(1), mixture)], [(F(1, 2), (F(1), F(0))), (F(1, 2), (F(0), F(1)))]
    ) == 1


# ---------------------------------------------------------------------------
# Fixture 1: 2-state HMM with 3 causal states; entropy vs state count
# ---------------------------------------------------------------------------

def test_reset_hmm_causal_states_statistical_complexity_and_stationarity(reset_analysis):
    hmm, analysis = reset_analysis
    assert stationary_hidden_distribution(hmm) == [F(21, 41), F(20, 41)]
    epsilon = analysis["epsilon_hmm"]
    validate_hmm(epsilon)
    assert analysis["causal_state_count"] == 3
    assert analysis["recurrent_belief_count"] == 3
    # The reachable set includes the transient initial prior: 4 beliefs total.
    assert len(analysis["reachable_beliefs"]) == 4
    assert tuple(analysis["class_masses"]) == fx.RESET_CAUSAL_MASSES
    assert analysis["causal_transition_Q"] == fx.RESET_EPSILON_Q
    assert epsilon.kernels == fx.reset_epsilon_hmm().kernels
    assert epsilon.initial == fx.RESET_CAUSAL_MASSES
    # Stationary check on the epsilon-machine state masses.
    Q = analysis["causal_transition_Q"]
    masses = analysis["class_masses"]
    for j in range(3):
        assert sum(masses[i] * Q[i][j] for i in range(3)) == masses[j]


def test_reset_hmm_three_causal_states_are_distinct_by_future_law(reset_analysis):
    hmm, analysis = reset_analysis
    basis = future_observable_basis(hmm)
    recurrent = [b for b, p in zip(analysis["reachable_beliefs"], analysis["stationary_belief_weights"]) if p > 0]
    assert len(recurrent) == 3
    for i in range(3):
        for j in range(i + 1, 3):
            assert not beliefs_future_equivalent(hmm, recurrent[i], recurrent[j], basis)
    # The transient prior is not future-equivalent to any recurrent belief.
    prior = tuple(hmm.initial)
    assert prior not in recurrent
    for b in recurrent:
        assert not beliefs_future_equivalent(hmm, prior, b, basis)
    # Next-symbol marginals distinguish all three causal states.
    marginals = [
        conditional_symbol_distribution(hmm, (o,))
        for o in fx.RESET_SYMBOLS
    ]
    assert marginals[0]["B"] == F(17, 20)
    assert marginals[1]["B"] == F(7, 8)
    assert marginals[2]["B"] == F(9, 10)
    assert len({tuple(sorted(m.items())) for m in marginals}) == 3


def test_reset_hmm_epsilon_machine_generates_same_process_all_horizons(reset_analysis):
    hmm, analysis = reset_analysis
    epsilon = analysis["epsilon_hmm"]
    equal, span_dim = processes_equal_all_horizons(hmm, hmm.initial, epsilon, epsilon.initial)
    assert equal
    assert span_dim == 2
    for length in range(1, 6):
        assert output_word_distribution(hmm, length) == output_word_distribution(epsilon, length)


def test_reset_hmm_state_count_and_entropy_orderings_diverge(reset_analysis):
    hmm, analysis = reset_analysis
    # No 1-state HMM generator: a one-state HMM emits iid symbols, and this
    # process is certified non-iid by an exact length-2 witness.
    violation = iid_violation(hmm, max_length=3)
    assert violation is not None
    assert violation["length"] == 2
    assert violation["word"] == ("A", "B")
    assert violation["probability"] == F(17, 400)
    assert violation["probability"] != violation["iid_product"]
    # A 2-state generator exists (reset_hmm) and 1 state is impossible, so the
    # minimum generative HMM state count is 2, strictly below causal-state count 3.
    assert hmm.n_states == 2
    assert analysis["causal_state_count"] == 3
    # Minimum generative HMM state count is exactly 2: existence (2-state
    # fixture) plus the exact non-iid witness excluding 1 state.
    assert violation is not None
    # Internal state entropy ordering vs state-count ordering:
    # 2-state generator: H(hidden) ~ 0.999571; 3-state epsilon-machine: C_mu ~ 0.662768.
    # Exact rational comparison: C_mu < H(hidden).
    assert entropy_cmp(analysis["class_masses"], hmm.initial) == -1
    assert entropy_bits_rounded(analysis["class_masses"]) == pytest.approx(0.662768204, abs=1e-8)
    assert entropy_bits_rounded(hmm.initial) == pytest.approx(0.999570839, abs=1e-8)
    # Also compare the entropy of the two 3-vs-2 state presentations explicitly:
    eps_entropy = entropy_bits_rounded(analysis["class_masses"])
    hidden_entropy = entropy_bits_rounded(hmm.initial)
    assert eps_entropy < hidden_entropy


def test_every_nontrivial_coarsening_of_causal_states_raises_next_symbol_entropy(reset_analysis):
    hmm, analysis = reset_analysis
    masses = list(analysis["class_masses"])
    Q = analysis["causal_transition_Q"]
    discrete_terms = [(masses[c], tuple(Q[c])) for c in range(3)]
    checked = 0
    for partition in markov.all_partitions([0, 1, 2]):
        if len(partition) == 3:
            continue
        checked += 1
        terms = []
        for block in partition:
            weight = sum(masses[c] for c in block)
            dist = tuple(
                sum(masses[c] * Q[c][j] for c in block) / weight for j in range(3)
            )
            terms.append((weight, dist))
        # Strict concavity of entropy: merging distinct next-symbol laws
        # strictly increases H(next symbol | rival state).
        assert entropy_sum_cmp(terms, discrete_terms) == 1
        assert entropy_sum_bits_rounded(terms) > entropy_sum_bits_rounded(discrete_terms)
    assert checked == 4  # one 1-block and three 2-block coarsenings of 3 classes


# ---------------------------------------------------------------------------
# Fixture 2: trace-equivalent but not probabilistically bisimilar chain
# ---------------------------------------------------------------------------

def test_trace_equivalence_strictly_coarser_than_probabilistic_bisimulation():
    chain = fx.trace_bisim_chain()
    markov.validate_chain(chain)
    bisim = markov.coarsest_probabilistic_bisimulation(chain)
    assert bisim == ((0,), (1,), (2,), (3,), (4,))
    brute = brute_force_bisimulation_partitions(chain)
    assert brute["coarsest"] == bisim
    assert brute["coarsest_is_unique"]
    assert brute["checked_partitions"] == 10  # Bell(3)*Bell(2) label-respecting partitions
    # Exact finite observable-span certificate: states 2 and 3 have identical
    # trace distributions for all finite words (span dim 3).
    basis = markov.trace_observable_basis(chain)
    assert len(basis) == 3
    assert all(b[2] == b[3] for b in basis)
    assert markov.same_trace_law(chain, 2, 3)
    assert markov.trace_equivalence_classes(chain) == [[0], [1], [2, 3], [4]]
    # All other pairs are distinguished by the exact span.
    for i in range(5):
        for j in range(i + 1, 5):
            if (i, j) != (2, 3):
                assert not markov.same_trace_law(chain, i, j)


def test_trace_equivalent_states_merge_to_smaller_exact_chain():
    chain = fx.trace_bisim_chain()
    merged = fx.trace_bisim_merged_chain()
    markov.validate_chain(merged)
    assert chain.n == 5
    assert merged.n == 4
    # All-horizon exact law equality from every old state to its merged image.
    for old, new in sorted(fx.TRACE_MERGED_MAP.items()):
        mu_old = tuple(F(1) if i == old else F(0) for i in range(5))
        mu_new = tuple(F(1) if i == new else F(0) for i in range(4))
        equal, dim = markov.labelled_chains_same_law_all_horizons(chain, mu_old, merged, mu_new)
        assert equal and dim == 3
    equal, dim = markov.labelled_chains_same_law_all_horizons(chain, chain.initial, merged, merged.initial)
    assert equal and dim == 3
    # The merge block {2,3} is not strongly lumpable / not a bisimulation block.
    assert not markov.is_strongly_lumpable(chain, ((0,), (1,), (2, 3), (4,)))
    # Finite prefix cross-check (exact Fractions, not a proof beyond certificate).
    for length in range(1, 5):
        assert output_word_distribution_from_chain(chain, length) == output_word_distribution_from_chain(
            merged, length
        )


def output_word_distribution_from_chain(chain: markov.LabelledMarkovChain, length: int):
    """Exact label-word distribution from chain.initial (independent of HMM code)."""
    n = chain.n
    labels = sorted(set(chain.labels))
    current = {(): list(chain.initial)}
    for _ in range(length):
        nxt = {}
        for word, vec in current.items():
            for lab in labels:
                # Emit label of current state, then transition.
                filtered = [vec[i] if chain.labels[i] == lab else F(0) for i in range(n)]
                if sum(filtered) == 0:
                    continue
                moved = [
                    sum(filtered[i] * chain.P[i][j] for i in range(n)) for j in range(n)
                ]
                nxt[word + (lab,)] = moved
        current = nxt
    return {word: sum(vec) for word, vec in current.items() if sum(vec) > 0}


# ---------------------------------------------------------------------------
# Fixture 3: controlled chain, distributional context, exact vs uniform
# ---------------------------------------------------------------------------

def test_controlled_chain_mixture_and_validation():
    chain = fx.controlled_input_chain()
    markov.validate_input_driven(chain)
    for p in (F(0), F(1, 4), F(1, 2), F(3, 4), F(1)):
        law = {0: F(1) - p, 1: p}
        mixed = markov.mix_iid_law(chain, law)
        explicit = fx.controlled_effective_chain(p, chain.initial)
        assert mixed.P == explicit.P
        assert mixed.labels == explicit.labels
        assert mixed.initial == explicit.initial
        markov.validate_chain(mixed)
    with pytest.raises(ValueError):
        fx.controlled_effective_chain(F(3, 2))


def test_controlled_chain_p_half_is_strongly_lumpable_while_p_zero_is_not():
    chain = fx.controlled_input_chain()
    part = fx.CONTROLLED_PARTITION
    # p=1/2: identical rows in block {0,1} -> strong lumpability / uniform abstraction.
    blue = fx.controlled_effective_chain(F(1, 2), fx.CONTROLLED_INIT_STATIONARY)
    assert markov.is_strongly_lumpable(blue, part)
    q_blue = markov.strong_quotient(blue, part)
    assert q_blue.P == fx.CONTROLLED_PARTITION_Q
    assert len(markov.coarsest_strong_lumping(blue)) == 2
    assert markov.coarsest_probabilistic_bisimulation(blue) == part
    brute = brute_force_bisimulation_partitions(blue)
    assert brute["coarsest"] == part and brute["coarsest_is_unique"]
    assert markov.minimizers(blue, fx.CONTROLLED_INIT_STATIONARY, "strong")["min_blocks"] == 2
    for init_name, init in (
        ("stationary", fx.CONTROLLED_INIT_STATIONARY),
        ("sym", fx.CONTROLLED_INIT_SYM),
        ("delta0", fx.CONTROLLED_INIT_DELTA0),
        ("uniform", fx.CONTROLLED_INIT_UNIFORM),
    ):
        eff = fx.controlled_effective_chain(F(1, 2), init)
        res = markov.exact_causal_abstraction(eff, part, init)
        assert res.ok and res.macro_kernel == fx.CONTROLLED_PARTITION_Q
        assert markov.minimizers(eff, init, "weak")["min_blocks"] == 2

    # p=0: same partition is not strongly lumpable; coarsest strong = 3 blocks.
    red = fx.controlled_effective_chain(F(0), fx.CONTROLLED_INIT_STATIONARY)
    assert not markov.is_strongly_lumpable(red, part)
    assert markov.coarsest_strong_lumping(red) == ((0,), (1,), (2,))
    brute_red = brute_force_bisimulation_partitions(red)
    assert brute_red["coarsest"] == ((0,), (1,), (2,))
    assert markov.minimizers(red, fx.CONTROLLED_INIT_STATIONARY, "strong")["min_blocks"] == 3
    assert not markov.uniform_causal_abstraction(red, part).ok
    assert markov.uniform_causal_abstraction(blue, part).ok


def test_distributional_context_changes_weak_lumpability_minimizer_and_history_witness():
    part = fx.CONTROLLED_PARTITION
    # p=0, initial law symmetric on block {0,1}: exact 2-block abstraction exists
    # even though the partition is not strongly lumpable.  Minimum weak blocks=2.
    eff_sym = fx.controlled_effective_chain(F(0), fx.CONTROLLED_INIT_SYM)
    res_sym = markov.weak_lumpability(eff_sym, part, fx.CONTROLLED_INIT_SYM)
    assert res_sym.ok and res_sym.macro_kernel == fx.CONTROLLED_PARTITION_Q
    # Macro block trajectories match the original block law for horizons 0..3.
    macro_sym = markov.weak_quotient(eff_sym, part, fx.CONTROLLED_INIT_SYM)
    for horizon in range(0, 4):
        blocks = markov.block_trajectory_distribution(eff_sym, part, horizon)
        macro_blocks = markov.block_trajectory_distribution(
            macro_sym, tuple((i,) for i in range(macro_sym.n)), horizon
        )
        assert blocks == macro_blocks
    hist_ok = history_markov_check(eff_sym, part, fx.CONTROLLED_INIT_SYM, max_history_length=4)
    assert hist_ok["ok"]
    mins_sym = markov.minimizers(eff_sym, fx.CONTROLLED_INIT_SYM, "weak")
    assert mins_sym["min_blocks"] == 2
    assert all(r["partition"] == part for r in mins_sym["minimizers"])

    # Same p=0 chain with initial state 0: weak lumpability fails and the
    # minimum label-respecting weak quotient grows to 3 (discrete).
    eff_delta = fx.controlled_effective_chain(F(0), fx.CONTROLLED_INIT_DELTA0)
    res_delta = markov.weak_lumpability(eff_delta, part, fx.CONTROLLED_INIT_DELTA0)
    assert not res_delta.ok
    hist_bad = history_markov_check(eff_delta, part, fx.CONTROLLED_INIT_DELTA0, max_history_length=4)
    assert not hist_bad["ok"]
    assert hist_bad["witness"] is not None
    assert hist_bad["witness"]["row_a"] != hist_bad["witness"]["row_b"]
    mins_delta = markov.minimizers(eff_delta, fx.CONTROLLED_INIT_DELTA0, "weak")
    assert mins_delta["min_blocks"] == 3
    assert all(r["partition"] == ((0,), (1,), (2,)) for r in mins_delta["minimizers"])

    # Uniform/stationary initial laws also admit the 2-block weak quotient at p=0.
    for init in (fx.CONTROLLED_INIT_UNIFORM, fx.CONTROLLED_INIT_STATIONARY):
        eff = fx.controlled_effective_chain(F(0), init)
        assert markov.weak_lumpability(eff, part, init).ok
        assert markov.minimizers(eff, init, "weak")["min_blocks"] == 2

    # p=1 mirrors p=0.
    eff1_sym = fx.controlled_effective_chain(F(1), fx.CONTROLLED_INIT_SYM)
    eff1_delta = fx.controlled_effective_chain(F(1), fx.CONTROLLED_INIT_DELTA0)
    assert markov.weak_lumpability(eff1_sym, part, fx.CONTROLLED_INIT_SYM).ok
    assert not markov.weak_lumpability(eff1_delta, part, fx.CONTROLLED_INIT_DELTA0).ok
    assert markov.minimizers(eff1_delta, fx.CONTROLLED_INIT_DELTA0, "weak")["min_blocks"] == 3


def test_controlled_chain_uniform_vs_exact_minimizers_differ_at_same_p_zero():
    part = fx.CONTROLLED_PARTITION
    # Same p=0, same initial law sym: exact/weak minimizer is 2 blocks, uniform/strong is 3.
    eff = fx.controlled_effective_chain(F(0), fx.CONTROLLED_INIT_SYM)
    assert markov.minimizers(eff, fx.CONTROLLED_INIT_SYM, "weak")["min_blocks"] == 2
    assert markov.minimizers(eff, fx.CONTROLLED_INIT_SYM, "strong")["min_blocks"] == 3
    # p=1/2 strong/uniform minimizer is 2 blocks for every initial law.
    eff_blue = fx.controlled_effective_chain(F(1, 2), fx.CONTROLLED_INIT_STATIONARY)
    assert markov.minimizers(eff_blue, fx.CONTROLLED_INIT_STATIONARY, "strong")["min_blocks"] == 2


# ---------------------------------------------------------------------------
# Independent exhaustive scan and artifacts
# ---------------------------------------------------------------------------

def test_exhaustive_small_chain_scan_abstraction_identities():
    counts = exhaustive_small_scan(denominator=2)
    assert counts["chains"] == 216
    assert counts["partitions"] == 2592
    assert counts["bisim_refinement_brute_mismatches"] == 0
    assert counts["strong_implies_uniform_trajectory_mismatches"] == 0
    assert counts["span_weak_implies_history_pass_mismatches"] == 0
    assert counts["span_failures_not_witnessed_within_bounded_depth"] == 0
    # Every non-weak partition in the scan got an exact bounded history witness.
    assert counts["consistent_span_and_history_failures"] > 0


def test_results_manifest_claims_and_notes_present():
    assert RESULTS_PATH.exists()
    assert MANIFEST_PATH.exists()
    assert CLAIMS_PATH.exists()
    assert NOTES_PATH.exists()
    results_bytes = RESULTS_PATH.read_bytes()
    manifest = json.loads(MANIFEST_PATH.read_text())
    assert manifest["results_sha256"] == hashlib.sha256(results_bytes).hexdigest()
    assert manifest["randomness"].startswith("none")
    results = json.loads(results_bytes)
    assert results["lane"] == "6-causal-stochastic"
    assert results["fixtures"]["reset_hmm"]["causal_state_count"] == 3
    assert results["fixtures"]["reset_hmm"]["minimum_generative_hmm_state_count"] == 2
    assert results["fixtures"]["reset_hmm"]["causal_state_persistent_bits"] == 2
    assert results["fixtures"]["reset_hmm"]["minimum_generative_persistent_bits"] == 1
    assert results["fixtures"]["trace_bisimulation"]["merged_state_count"] == 4
    assert results["fixtures"]["trace_bisimulation"]["bisimulation_matches_brute_force"] is True
    assert results["fixtures"]["controlled_lumpability"]["p_laws"]["strong_lumpable"]["0"] is False
    assert results["fixtures"]["controlled_lumpability"]["p_laws"]["strong_lumpable"]["1/2"] is True
    # claims.tsv header + rows with statuses; notes contains theorem markers.
    lines = [ln for ln in CLAIMS_PATH.read_text().splitlines() if ln.strip()]
    assert lines[0].startswith("id\tclaim\tstatus")
    assert len(lines) >= 8
    for line in lines[1:]:
        fields = line.split("\t")
        assert len(fields) >= 8
        assert fields[0].startswith("L6R5B-")
        assert fields[2] in {"proved", "independently reproduced", "conjectural", "refuted"}
    notes = NOTES_PATH.read_text()
    for token in ("Theorem 1", "Theorem 2", "Theorem 3", "Counterexample"):
        assert token in notes

def test_equal_law_models_share_intrinsic_minimum_state_count_collapse(reset_analysis):
    """Theorem 1 sanity on the reset fixture: equal E-restricted laws give the
    same intrinsic minimum state count, even though the two presentations have
    different state counts."""
    hmm, analysis = reset_analysis
    epsilon = analysis["epsilon_hmm"]
    equal, _ = processes_equal_all_horizons(hmm, hmm.initial, epsilon, epsilon.initial)
    assert equal
    # Both presentations of the same law cannot be generated by a 1-state HMM
    # (same non-iid law), and a 2-state generator exists (reset_hmm), so the
    # minimum over the intrinsic class of finite HMMs is 2 for both.
    assert iid_violation(hmm, max_length=3) is not None
    assert iid_violation(epsilon, max_length=3) is not None
    assert hmm.n_states == 2
    assert analysis["causal_state_count"] == 3
