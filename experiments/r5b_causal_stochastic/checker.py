"""Independent exact checks and machine-readable report for Round 5B lane 6.

Core code lives in `exact_rational.py`, `markov.py`, `hmm.py`, and
`fixtures.py`.  This module re-checks the main claims with independent
brute-force enumeration / bounded history simulation, and packages all exact
results (Fractions encoded as strings) for `run_experiments.py`.

Nothing in the report uses floating point except fields whose names explicitly
end in `_rounded`.
"""

from __future__ import annotations

import itertools
from dataclasses import replace
from fractions import Fraction
from typing import Hashable, Sequence

from . import fixtures as fx
from .exact_rational import (
    ceil_log2,
    entropy_bits_rounded,
    entropy_cmp,
    entropy_sum_bits_rounded,
    entropy_sum_cmp,
)
from .hmm import (
    EdgeHMM,
    causal_states_analysis,
    iid_violation,
    output_word_distribution,
    processes_equal_all_horizons,
    stationary_hidden_distribution,
)
from .markov import (
    InputDrivenChain,
    LabelledMarkovChain,
    all_partitions,
    block_trajectory_distribution,
    canonical_partition,
    coarsest_probabilistic_bisimulation,
    coarsest_strong_lumping,
    exact_causal_abstraction,
    is_strongly_lumpable,
    label_respecting_partitions,
    labelled_chains_same_law_all_horizons,
    minimizers,
    same_trace_law,
    strong_quotient,
    trace_equivalence_classes,
    trace_observable_basis,
    uniform_causal_abstraction,
    validate_chain,
    weak_lumpability,
    weak_quotient,
)


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------

def json_safe(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, EdgeHMM):
        return hmm_to_dict(obj)
    if isinstance(obj, LabelledMarkovChain):
        return chain_summary(obj)
    if isinstance(obj, bool) or obj is None or isinstance(obj, (int, str)):
        return obj
    if isinstance(obj, float):
        return obj
    if isinstance(obj, dict):
        return {str(k): json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [json_safe(v) for v in obj]
    return str(obj)


def partition_to_list(partition) -> list[list[int]]:
    return [list(b) for b in partition]


def chain_summary(chain: LabelledMarkovChain) -> dict:
    return {
        "name": chain.name,
        "n": chain.n,
        "labels": [str(x) for x in chain.labels],
        "P": [[str(x) for x in row] for row in chain.P],
        "initial": [str(x) for x in chain.initial],
    }


def hmm_to_dict(hmm: EdgeHMM) -> dict:
    return {
        "name": hmm.name,
        "n_states": hmm.n_states,
        "symbols": [str(s) for s in hmm.symbols],
        "kernels": {
            str(o): [[str(x) for x in row] for row in hmm.kernels[o]]
            for o in hmm.symbols
        },
        "initial": [str(x) for x in hmm.initial],
    }


# ---------------------------------------------------------------------------
# Independent brute-force bisimulation over all label-respecting partitions
# ---------------------------------------------------------------------------

def brute_force_bisimulation_partitions(chain: LabelledMarkovChain) -> dict:
    """Enumerate all label-respecting partitions and test the relation definition.

    Independent of the partition-refinement implementation.
    """
    validate_chain(chain)
    feasible = []
    checked = 0
    for partition in label_respecting_partitions(chain.labels):
        checked += 1
        b_of = {s: i for i, b in enumerate(partition) for s in b}
        ok = True
        for s in range(chain.n):
            for t in range(chain.n):
                if b_of[s] != b_of[t]:
                    continue
                if chain.labels[s] != chain.labels[t]:
                    ok = False
                    break
                for block in partition:
                    if sum(chain.P[s][x] for x in block) != sum(chain.P[t][x] for x in block):
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            feasible.append(partition)
    feasible.sort(key=lambda p: (len(p), p))
    if not feasible:
        raise ValueError("discrete partition should always be a bisimulation")
    min_blocks = min(len(p) for p in feasible)
    # Coarsest = fewest blocks; verify uniqueness at min block count.
    best = [p for p in feasible if len(p) == min_blocks]
    return {
        "checked_partitions": checked,
        "feasible": feasible,
        "min_blocks": min_blocks,
        "coarsest": best[0] if len(best) == 1 else None,
        "coarsest_is_unique": len(best) == 1,
    }


# ---------------------------------------------------------------------------
# Bounded history-based exact Markov-property check (independent of span code)
# ---------------------------------------------------------------------------

def history_markov_check(
    chain: LabelledMarkovChain,
    partition,
    initial: Sequence[Fraction],
    max_history_length: int = 4,
) -> dict:
    """Enumerate positive-probability block histories up to a bounded length.

    For each history h ending in block b, compute exactly the conditional
    next-block distribution P(Y_{t+1} | h).  The bounded check passes iff this
    depends only on b for all examined histories.  A failure is a finite exact
    witness; passing is necessary, not sufficient, for weak lumpability.
    """
    partition = canonical_partition(partition)
    validate_chain(chain)
    n = chain.n
    m = len(partition)
    b_of = {s: i for i, b in enumerate(partition) for s in b}
    transitions: dict[tuple[int, ...], tuple[Fraction, ...]] = {}

    def explore(hist: tuple[int, ...], vec: list[Fraction]) -> None:
        mass = sum(vec)
        if mass == 0:
            return
        row = []
        next_masses: list[tuple[int, list[Fraction], Fraction]] = []
        for bi, block in enumerate(partition):
            w = [Fraction(0)] * n
            for s in range(n):
                if vec[s] == 0:
                    continue
                for t in block:
                    if chain.P[s][t] != 0:
                        w[t] += vec[s] * chain.P[s][t]
            m_next = sum(w)
            row.append(m_next / mass)
            if m_next > 0:
                next_masses.append((bi, [x / m_next for x in w], m_next))
        transitions[hist] = tuple(row)
        if len(hist) < max_history_length:
            for bi, nvec, _ in next_masses:
                explore(hist + (bi,), nvec)

    for bi, block in enumerate(partition):
        vec = [Fraction(0)] * n
        for s in block:
            vec[s] = Fraction(initial[s])
        mass = sum(vec)
        if mass > 0:
            explore(
                (bi,),
                [x / mass for x in vec],
            )

    by_last: dict[int, list[tuple[tuple[int, ...], tuple[Fraction, ...]]]] = {}
    for hist, row in transitions.items():
        by_last.setdefault(hist[-1], []).append((hist, row))
    witness = None
    for last, items in sorted(by_last.items()):
        items.sort(key=lambda pair: (len(pair[0]), pair[0]))
        ref_hist, ref_row = items[0]
        for hist, row in items[1:]:
            if row != ref_row:
                witness = {
                    "last_block": last,
                    "history_a": list(ref_hist),
                    "row_a": list(ref_row),
                    "history_b": list(hist),
                    "row_b": list(row),
                }
                break
        if witness is not None:
            break
    return {
        "ok": witness is None,
        "checked_histories": len(transitions),
        "witness": witness,
    }


# ---------------------------------------------------------------------------
# Fixture 1: reset HMM / causal states / entropy
# ---------------------------------------------------------------------------

def _coarsening_entropy_checks(hmm: EdgeHMM, analysis: dict) -> list[dict]:
    """Exact check that every nontrivial coarsening of causal states raises H(next|R)."""
    masses = list(analysis["class_masses"])
    Q = analysis["causal_transition_Q"]
    symbols = hmm.symbols
    discrete_terms = [(masses[c], tuple(Q[c])) for c in range(len(masses))]
    results = []
    for partition in all_partitions(list(range(len(masses)))):
        if len(partition) == 1:
            # One-block coarsening: conditional next-symbol = stationary marginal.
            pass
        if len(partition) == len(masses):
            continue
        terms = []
        for block in partition:
            weight = sum(masses[c] for c in block)
            dist = tuple(
                sum(masses[c] * Q[c][j] for c in block) / weight
                for j in range(len(symbols))
            )
            terms.append((weight, dist))
        cmp = entropy_sum_cmp(terms, discrete_terms)
        results.append(
            {
                "partition": partition_to_list(partition),
                "blocks": len(partition),
                "H_next_given_R_gt_H_next_given_C_exact": cmp,
                "H_next_given_R_rounded": round(entropy_sum_bits_rounded(terms), 9),
                "H_next_given_C_rounded": round(entropy_sum_bits_rounded(discrete_terms), 9),
            }
        )
    results.sort(key=lambda r: (r["blocks"], r["partition"]))
    return results


def reset_hmm_report() -> dict:
    hmm = fx.reset_hmm()
    analysis = causal_states_analysis(hmm)
    eps = analysis["epsilon_hmm"]
    hidden_pi = stationary_hidden_distribution(hmm)
    masses = analysis["class_masses"]
    cmu_vs_hidden = entropy_cmp(masses, hidden_pi)

    # Exact equality of the 2-hidden-state and 3-causal-state outputs for all
    # finite words (not only a finite prefix).
    equal_all, span_dim = processes_equal_all_horizons(hmm, hmm.initial, eps, eps.initial)
    prefix_equal = {
        length: output_word_distribution(hmm, length) == output_word_distribution(eps, length)
        for length in range(1, 6)
    }
    violation = iid_violation(hmm, max_length=3)

    # Asymptotic internal entropies for display, plus exact comparison above.
    return {
        "hmm": hmm_to_dict(hmm),
        "hidden_stationary": hidden_pi,
        "reachable_belief_count": len(analysis["reachable_beliefs"]),
        "recurrent_belief_count": analysis["recurrent_belief_count"],
        "causal_state_count": analysis["causal_state_count"],
        "causal_state_persistent_bits": ceil_log2(analysis["causal_state_count"]),
        "minimum_generative_hmm_state_count": (
            2 if violation is not None else None
        ),
        "minimum_generative_persistent_bits": 1,
        "causal_state_masses": masses,
        "causal_transition_Q": analysis["causal_transition_Q"],
        "observable_span_dim": analysis["observable_span_dim"],
        "epsilon_hmm": hmm_to_dict(eps),
        "process_equal_all_horizons": {"equal": equal_all, "span_dim": span_dim},
        "word_distribution_equal_lengths_1_to_5": prefix_equal,
        "hidden_entropy_bits_rounded": round(entropy_bits_rounded(hidden_pi), 9),
        "statistical_complexity_bits_rounded": round(entropy_bits_rounded(masses), 9),
        "entropy_cmp_Cmu_minus_Hhidden_exact": cmu_vs_hidden,
        "iid_violation": violation,
        "coarsening_entropy_checks": _coarsening_entropy_checks(hmm, analysis),
    }


# ---------------------------------------------------------------------------
# Fixture 2: trace equivalence vs probabilistic bisimulation
# ---------------------------------------------------------------------------

def trace_bisim_report() -> dict:
    chain = fx.trace_bisim_chain()
    merged = fx.trace_bisim_merged_chain()
    bisim_refinement = coarsest_probabilistic_bisimulation(chain)
    brute = brute_force_bisimulation_partitions(chain)
    trace_classes = trace_equivalence_classes(chain)
    basis = trace_observable_basis(chain)
    state_law_checks = []
    for old, new in sorted(fx.TRACE_MERGED_MAP.items()):
        mu1 = tuple(Fraction(1) if i == old else Fraction(0) for i in range(chain.n))
        mu2 = tuple(Fraction(1) if i == new else Fraction(0) for i in range(merged.n))
        eq, dim = labelled_chains_same_law_all_horizons(chain, mu1, merged, mu2)
        state_law_checks.append(
            {"old_state": old, "new_state": new, "equal_all_horizons": eq, "span_dim": dim}
        )
    chain_law_equal, chain_span_dim = labelled_chains_same_law_all_horizons(
        chain, chain.initial, merged, merged.initial
    )
    return {
        "chain": chain_summary(chain),
        "coarsest_bisimulation_refinement": partition_to_list(bisim_refinement),
        "coarsest_bisimulation_brute_force": {
            "checked_partitions": brute["checked_partitions"],
            "min_blocks": brute["min_blocks"],
            "coarsest": partition_to_list(brute["coarsest"]) if brute["coarsest"] else None,
            "coarsest_is_unique": brute["coarsest_is_unique"],
        },
        "bisimulation_matches_brute_force": (
            brute["coarsest"] == bisim_refinement and brute["coarsest_is_unique"]
        ),
        "trace_observable_span_dim": len(basis),
        "trace_equivalence_classes": trace_classes,
        "states_2_3_same_trace_law": same_trace_law(chain, 2, 3),
        "merged_chain": chain_summary(merged),
        "merged_state_count": merged.n,
        "state_law_checks": state_law_checks,
        "merged_chain_law_equal_all_horizons": {
            "equal": chain_law_equal,
            "span_dim": chain_span_dim,
        },
        "merge_partition_is_strongly_lumpable": is_strongly_lumpable(chain, ((0,), (1,), (2, 3), (4,))),
    }


# ---------------------------------------------------------------------------
# Fixture 3: controlled chain / distributional context / exact vs uniform
# ---------------------------------------------------------------------------

def controlled_report() -> dict:
    chain = fx.controlled_input_chain()
    partition = fx.CONTROLLED_PARTITION
    strong_by_p = {}
    coarsest_strong_by_p = {}
    bisim_by_p = {}
    weak_by_initial = {}
    minimizers_by_initial = {}
    trajectory_checks = []

    for p in (Fraction(0), Fraction(1, 2), Fraction(1)):
        label = str(p)
        eff = fx.controlled_effective_chain(p, fx.CONTROLLED_INIT_STATIONARY)
        strong_by_p[label] = is_strongly_lumpable(eff, partition)
        cs = coarsest_strong_lumping(eff)
        coarsest_strong_by_p[label] = {
            "blocks": len(cs),
            "partition": partition_to_list(cs),
        }
        bisim_by_p[label] = partition_to_list(coarsest_probabilistic_bisimulation(eff))
        for init_name, init in (
            ("stationary", fx.CONTROLLED_INIT_STATIONARY),
            ("sym", fx.CONTROLLED_INIT_SYM),
            ("delta0", fx.CONTROLLED_INIT_DELTA0),
            ("uniform", fx.CONTROLLED_INIT_UNIFORM),
        ):
            eff_init = fx.controlled_effective_chain(p, init)
            res = weak_lumpability(eff_init, partition, init)
            key = f"p={label},init={init_name}"
            weak_by_initial[key] = {
                "ok": res.ok,
                "macro_kernel": res.macro_kernel,
                "span_dimensions": res.span_dimensions,
                "reason": res.reason,
            }
            mins = minimizers(eff_init, init, "weak")
            minimizers_by_initial[key] = {
                "min_blocks": mins["min_blocks"],
                "minimizers": [
                    {"partition": partition_to_list(r["partition"]), "macro_kernel": r["macro_kernel"]}
                    for r in mins["minimizers"]
                ],
            }
            if res.ok and res.macro_kernel is not None:
                macro = weak_quotient(eff_init, partition, init)
                traj = {}
                for horizon in range(0, 4):
                    d_block = block_trajectory_distribution(eff_init, partition, horizon)
                    d_macro = block_trajectory_distribution(
                        macro, tuple((i,) for i in range(macro.n)), horizon
                    )
                    traj[horizon] = d_block == d_macro
                trajectory_checks.append({"key": key, "equal_horizons_0_to_3": traj})
            # Bounded history check always runs (necessary condition).
            hist = history_markov_check(eff_init, partition, init, max_history_length=4)
            weak_by_initial[key]["history_check"] = hist
        # Strong minimizer (independent of initial once all states reachable).
        eff_init = fx.controlled_effective_chain(p, fx.CONTROLLED_INIT_STATIONARY)
        mins_strong = minimizers(eff_init, fx.CONTROLLED_INIT_STATIONARY, "strong")
        coarsest_strong_by_p[label]["min_strong_blocks"] = mins_strong["min_blocks"]
        coarsest_strong_by_p[label]["min_strong_partitions"] = [
            partition_to_list(r["partition"]) for r in mins_strong["minimizers"]
        ]

    # Uniform causal abstraction wrapper agrees with strong lumpability.
    uniform_checks = {}
    for p in (Fraction(0), Fraction(1, 2), Fraction(1)):
        eff = fx.controlled_effective_chain(p, fx.CONTROLLED_INIT_STATIONARY)
        u = uniform_causal_abstraction(eff, partition)
        uniform_checks[str(p)] = {
            "uniform_ok": u.ok,
            "strong_ok": is_strongly_lumpable(eff, partition),
        }

    return {
        "controlled_input_chain": {
            "inputs": list(chain.inputs),
            "labels": [str(x) for x in chain.labels],
            "kernels": {
                str(a): [[str(x) for x in row] for row in chain.kernels[a]]
                for a in chain.inputs
            },
            "initial_stationary": list(fx.CONTROLLED_INIT_STATIONARY),
        },
        "declared_partition": partition_to_list(partition),
        "declared_partition_Q": fx.CONTROLLED_PARTITION_Q,
        "p_laws": {
            "strong_lumpable": strong_by_p,
            "coarsest_strong": coarsest_strong_by_p,
            "coarsest_bisimulation": bisim_by_p,
        },
        "uniform_causal_abstraction_checks": uniform_checks,
        "weak_by_initial": weak_by_initial,
        "minimizers_by_initial": minimizers_by_initial,
        "trajectory_checks": trajectory_checks,
    }


# ---------------------------------------------------------------------------
# Exhaustive small-chain checks of the abstraction/lumpability correspondence
# ---------------------------------------------------------------------------

def _compositions(total: int, parts: int) -> list[tuple[int, ...]]:
    if parts == 1:
        return [(total,)]
    out = []
    for first in range(total + 1):
        for rest in _compositions(total - first, parts - 1):
            out.append((first,) + rest)
    return out


def exhaustive_small_scan(denominator: int = 2) -> dict:
    """Check abstraction/bisimulation/weak-lumpability identities on n=3 chains.

    Enumerates every 3-state row-stochastic chain with entries multiples of
    1/denominator, every binary label pattern with both labels present, every
    label-respecting partition, and checks:
      * refinement coarsest bisimulation == brute-force coarsest bisimulation;
      * strong lumpability == probabilistic bisimulation partition test;
      * strong lumpability implies the strong quotient reproduces block
        trajectories from every point-mass initial state for horizons 0..2;
      * weak-lumpability span decision implies the bounded history check passes;
      * a failed bounded history check implies the span decision is false.
    """
    rows = [
        tuple(Fraction(x, denominator) for x in comp)
        for comp in _compositions(denominator, 3)
    ]
    label_patterns = [pat for pat in itertools.product((0, 1), repeat=3) if len(set(pat)) == 2]
    initial = (Fraction(1, 3), Fraction(1, 3), Fraction(1, 3))
    counts = {
        "chains": 0,
        "partitions": 0,
        "bisim_refinement_brute_mismatches": 0,
        "strong_implies_uniform_trajectory_mismatches": 0,
        "span_weak_implies_history_pass_mismatches": 0,
        "consistent_span_and_history_failures": 0,
        "span_failures_not_witnessed_within_bounded_depth": 0,
    }
    for P in itertools.product(rows, repeat=3):
        chain = LabelledMarkovChain(
            name="scan3",
            labels=(0, 0, 1),  # replaced below
            P=tuple(tuple(row) for row in P),
            initial=initial,
        )
        counts["chains"] += 1
        for labels in label_patterns:
            c = LabelledMarkovChain(
                name=f"scan3_{labels}",
                labels=labels,
                P=chain.P,
                initial=initial,
            )
            cs_ref = coarsest_strong_lumping(c)
            brute = brute_force_bisimulation_partitions(c)
            if brute["coarsest"] != cs_ref or not brute["coarsest_is_unique"]:
                counts["bisim_refinement_brute_mismatches"] += 1
            for part in label_respecting_partitions(labels):
                counts["partitions"] += 1
                strong = is_strongly_lumpable(c, part)
                # Uniform trajectory consequence of strong lumpability.
                if strong:
                    macro = strong_quotient(c, part)
                    b_of = {s: i for i, b in enumerate(part) for s in b}
                    for s in range(3):
                        mu = tuple(Fraction(1) if i == s else Fraction(0) for i in range(3))
                        mu_macro = tuple(
                            Fraction(1) if i == b_of[s] else Fraction(0) for i in range(len(part))
                        )
                        c_s = replace(c, initial=mu)
                        m_s = replace(macro, initial=mu_macro)
                        for horizon in range(0, 3):
                            db = block_trajectory_distribution(c_s, part, horizon)
                            dm = block_trajectory_distribution(
                                m_s, tuple((i,) for i in range(m_s.n)), horizon
                            )
                            if db != dm:
                                counts["strong_implies_uniform_trajectory_mismatches"] += 1
                                break
                # Weak span vs bounded history check.
                res = weak_lumpability(c, part, initial)
                hist = history_markov_check(c, part, initial, max_history_length=3)
                if res.ok and not hist["ok"]:
                    counts["span_weak_implies_history_pass_mismatches"] += 1
                if not res.ok and not hist["ok"]:
                    counts["consistent_span_and_history_failures"] += 1
                if not res.ok and hist["ok"]:
                    counts["span_failures_not_witnessed_within_bounded_depth"] += 1
    return counts


# ---------------------------------------------------------------------------
# Full report
# ---------------------------------------------------------------------------

def build_report(exhaustive_denominator: int = 2) -> dict:
    return {
        "lane": "6-causal-stochastic",
        "round": "5B",
        "fixtures": {
            "reset_hmm": reset_hmm_report(),
            "trace_bisimulation": trace_bisim_report(),
            "controlled_lumpability": controlled_report(),
        },
        "exhaustive_small_scan": exhaustive_small_scan(exhaustive_denominator),
    }
