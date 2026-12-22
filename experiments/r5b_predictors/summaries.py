"""Cheap computable summaries (features) of an explicit finite region/context.

Every feature is an exact deterministic function of the transition/output
tables and the declared singleton open-loop context.  No feature peeks at the
cost values.  Horizons are fixed small integers (declared in constants) so a
feature vector is a bounded-horizon behavioral summary; this is precisely the
class for which the lane's no-go theorem constructs indistinguishable pairs
with different unbounded costs.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import product
from math import log2
from typing import Any, Hashable, Mapping, Sequence

from experiments.context4_partial.semantics import (
    DC,
    MealyMachine,
    PartialObservationContext,
    validate_context,
    validate_machine,
)

from .core import (
    active_inputs_of,
    canonical_label_histogram,
    count_classes,
    gf2_rank,
    is_dc,
    label_key,
    rational_rank,
    reachable_states_under_active,
    refine_partition,
)

# Fixed, declared feature horizons (not tuned to any held-out split).
ALPHA_HORIZON = 3
TRACE_SUPPORT_HORIZON = 3
NERODE_HORIZON = 5
HANKEL_MAX_PREFIX = 2
CUT_TOTAL_LENGTH = 3
PREDICTIVE_HORIZON = 2
CAUSAL_HISTORY = 2
CAUSAL_FUTURE = 2
WORD_MAX_LENGTH = max(
    2 * HANKEL_MAX_PREFIX,
    CUT_TOTAL_LENGTH,
    PREDICTIVE_HORIZON,
    CAUSAL_HISTORY + CAUSAL_FUTURE,
)
BEHAVIOR_HORIZON_MAX = max(WORD_MAX_LENGTH, NERODE_HORIZON)

# ---------------------------------------------------------------------------
# Exact rational entropy helper
# ---------------------------------------------------------------------------


def entropy_bits_from_counts(counts: Sequence[int]) -> float:
    total = sum(counts)
    if total <= 1:
        return 0.0
    out = 0.0
    for c in counts:
        if c > 0:
            p = c / total
            out -= p * log2(p)
    return out


def entropy_bits_from_fractions(probs: Sequence[Fraction]) -> float:
    out = 0.0
    for p in probs:
        if p > 0:
            out -= float(p) * log2(float(p))
    return out


# ---------------------------------------------------------------------------
# Word simulation maps
# ---------------------------------------------------------------------------


def build_word_maps(
    region: MealyMachine,
    ctx: PartialObservationContext,
    max_length: int = WORD_MAX_LENGTH,
) -> dict[str, Any]:
    """Exact prefix DP over all input words up to ``max_length``.

    Requires a singleton declared initial state (all exhaustive-scan domains
    and summary fixtures have S0={0}).  Returns maps keyed by input word tuple:
      states[word] = state after reading word,
      traces[word] = tuple of observed labels (raw observation_map values).
    """
    if len(region.initial) != 1:
        raise ValueError("build_word_maps requires a singleton initial state")
    validate_machine(region)
    validate_context(region, ctx)
    active = active_inputs_of(ctx)
    start = region.initial[0]
    states: dict[tuple, Hashable] = {(): start}
    traces: dict[tuple, tuple[Any, ...]] = {(): ()}
    for length in range(1, max_length + 1):
        for word in product(active, repeat=length):
            prefix = word[:-1]
            a = word[-1]
            s_prev = states[prefix]
            s_next, b = region.step(s_prev, a)
            states[word] = s_next
            traces[word] = traces[prefix] + (ctx.observation_map[b],)
    return {
        "active": active,
        "states": states,
        "traces": traces,
    }


def _words_of_length(active: Sequence[Hashable], length: int) -> list[tuple]:
    if length == 0:
        return [()]
    return list(product(active, repeat=length))


def _trace_key(trace: Sequence[Any]) -> tuple[str, ...]:
    return tuple(label_key(v) for v in trace)


def _binary_matrix_from_labels(matrix: Sequence[Sequence[Any]]) -> list[list[int]] | None:
    rows: list[list[int]] = []
    for row in matrix:
        out_row = []
        for v in row:
            if is_dc(v) or v not in (0, 1):
                return None
            out_row.append(int(v))
        rows.append(out_row)
    return rows


# ---------------------------------------------------------------------------
# Core summary computation
# ---------------------------------------------------------------------------


def compute_summaries(
    region: MealyMachine,
    ctx: PartialObservationContext,
) -> dict[str, Any]:
    """Compute all declared compact summaries for one (R, E) instance."""
    validate_machine(region)
    validate_context(region, ctx)
    active = active_inputs_of(ctx)
    reachable = reachable_states_under_active(region, ctx)
    word_maps = build_word_maps(region, ctx, WORD_MAX_LENGTH)
    traces = word_maps["traces"]

    def obs_out(s: Hashable, a: Hashable) -> Any:
        return ctx.observation_map[region.output[(s, a)]]

    reachable_matrix_labels = [
        [obs_out(s, a) for a in active] for s in reachable
    ]
    init_matrix_labels = [
        [obs_out(s, a) for a in active] for s in region.initial
    ]

    # --- output image / histogram / entropy / rank -------------------------
    flat_reachable = [v for row in reachable_matrix_labels for v in row]
    flat_init = [v for row in init_matrix_labels for v in row]
    out_image_size = len({label_key(v) for v in flat_reachable})
    init_hist = canonical_label_histogram(flat_init)
    reach_hist = canonical_label_histogram(flat_reachable)
    init_counts = [c for _, c in init_hist]
    reach_counts = [c for _, c in reach_hist]
    out_entropy_init = entropy_bits_from_counts(init_counts)
    out_entropy_reach = entropy_bits_from_counts(reach_counts)

    init_bin = _binary_matrix_from_labels(init_matrix_labels)
    reach_bin = _binary_matrix_from_labels(reachable_matrix_labels)
    out_rank_init_gf2 = gf2_rank(init_bin) if init_bin is not None else None
    out_rank_init_q = rational_rank(init_bin) if init_bin is not None else None
    out_rank_reach_gf2 = gf2_rank(reach_bin) if reach_bin is not None else None
    out_rank_reach_q = rational_rank(reach_bin) if reach_bin is not None else None

    # --- per-time alphabet projection and output-process marginals --------
    alpha_profile: list[tuple[str, ...]] = []
    marginal_keys: list[tuple[tuple[str, int], ...]] = []
    marginal_entropies: list[float] = []
    for t in range(1, ALPHA_HORIZON + 1):
        labels_t = [traces[w][-1] for w in _words_of_length(active, t)]
        alpha_profile.append(tuple(sorted({label_key(v) for v in labels_t})))
        hist_t = canonical_label_histogram(labels_t)
        marginal_keys.append(hist_t)
        marginal_entropies.append(
            entropy_bits_from_counts([c for _, c in hist_t])
        )

    # --- finite-prefix / automaton summaries -------------------------------
    trace_support = len(
        {
            _trace_key(traces[w])
            for w in _words_of_length(active, TRACE_SUPPORT_HORIZON)
        }
    )
    nerode_counts = []
    for h in range(1, NERODE_HORIZON + 1):
        cls = refine_partition(
            reachable,
            active,
            lambda s, a: obs_out(s, a),
            lambda s, a: region.transition[(s, a)],
            max_rounds=h,
        )
        nerode_counts.append(count_classes(cls))
    nerode_stable_at_4 = nerode_counts[3] == nerode_counts[4]

    # --- Hankel / cut ranks (binary observed labels only) -------------------
    all_word_labels_binary = True
    for length in range(1, WORD_MAX_LENGTH + 1):
        for w in _words_of_length(active, length):
            v = traces[w][-1]
            if is_dc(v) or v not in (0, 1):
                all_word_labels_binary = False
                break
        if not all_word_labels_binary:
            break

    hankel_gf2 = hankel_q = cut_gf2 = cut_q = None
    if all_word_labels_binary:

        def terminal_value(word: tuple) -> int:
            if not word:
                return 0
            return int(traces[word][-1])

        prefixes = []
        for length in range(0, HANKEL_MAX_PREFIX + 1):
            prefixes.extend(_words_of_length(active, length))
        hankel_matrix = [
            [terminal_value(u + v) for v in prefixes] for u in prefixes
        ]
        hankel_gf2 = gf2_rank(hankel_matrix)
        hankel_q = rational_rank(hankel_matrix)

        cut_gf2_list: list[int] = []
        cut_q_list: list[int] = []
        for t in range(0, CUT_TOTAL_LENGTH + 1):
            rows_words = _words_of_length(active, t)
            cols_words = _words_of_length(active, CUT_TOTAL_LENGTH - t)
            matrix = [
                [terminal_value(u + v) for v in cols_words]
                for u in rows_words
            ]
            cut_gf2_list.append(gf2_rank(matrix))
            cut_q_list.append(rational_rank(matrix))
        cut_gf2 = tuple(cut_gf2_list)
        cut_q = tuple(cut_q_list)

    # --- state predictive classes / output-process causal states -----------
    predictive_signatures = []
    for s in reachable:
        sig_counts: dict[tuple[str, ...], int] = {}
        for word in product(active, repeat=PREDICTIVE_HORIZON):
            cur = s
            trace = []
            for a in word:
                cur, b = region.step(cur, a)
                trace.append(ctx.observation_map[b])
            key = _trace_key(trace)
            sig_counts[key] = sig_counts.get(key, 0) + 1
        predictive_signatures.append(tuple(sorted(sig_counts.items())))
    predictive_state_classes = len(set(predictive_signatures))

    total_len = CAUSAL_HISTORY + CAUSAL_FUTURE
    joint: dict[tuple[str, ...], dict[tuple[str, ...], int]] = {}
    history_totals: dict[tuple[str, ...], int] = {}
    for word in product(active, repeat=total_len):
        trace = traces[word]
        hist = _trace_key(trace[:CAUSAL_HISTORY])
        fut = _trace_key(trace[CAUSAL_HISTORY:])
        joint.setdefault(hist, {})
        joint[hist][fut] = joint[hist].get(fut, 0) + 1
        history_totals[hist] = history_totals.get(hist, 0) + 1

    conditional_keys: dict[tuple[str, ...], tuple] = {}
    total_words = len(active) ** total_len
    for hist, fut_counts in joint.items():
        total = history_totals[hist]
        conditional_keys[hist] = tuple(
            sorted(
                (fut, Fraction(count, total))
                for fut, count in fut_counts.items()
            )
        )
    causal_state_classes: dict[tuple, list[tuple[str, ...]]] = {}
    for hist, cond in conditional_keys.items():
        causal_state_classes.setdefault(cond, []).append(hist)
    causal_state_count = len(causal_state_classes)
    class_probs = [
        Fraction(sum(history_totals[h] for h in hists), total_words)
        for hists in causal_state_classes.values()
    ]
    causal_state_distribution = tuple(sorted(class_probs))
    statistical_complexity = entropy_bits_from_fractions(class_probs)
    history_distribution = [
        Fraction(count, total_words) for count in history_totals.values()
    ]
    history_entropy = entropy_bits_from_fractions(history_distribution)

    # --- assemble raw feature dictionary -----------------------------------
    features: dict[str, Any] = {
        # syntactic (cheap table reachability) features
        "n_states_syntactic": len(region.states),
        "reachable_state_count": len(reachable),
        # output image / histogram / entropy / rank
        "out_image_size": out_image_size,
        "init_out_histogram": init_hist,
        "reachable_out_histogram": reach_hist,
        "out_entropy_init_bits": out_entropy_init,
        "out_entropy_reachable_bits": out_entropy_reach,
        "out_rank_init_gf2": out_rank_init_gf2,
        "out_rank_init_q": out_rank_init_q,
        "out_rank_reachable_gf2": out_rank_reach_gf2,
        "out_rank_reachable_q": out_rank_reach_q,
        # per-time alphabet projection + process marginals
        "alpha_profile_H3": tuple(alpha_profile),
        "marginal_histogram_profile_H3": tuple(marginal_keys),
        "marginal_entropy_profile_H3": tuple(marginal_entropies),
        # finite-prefix / automaton summaries
        "trace_support_H3": trace_support,
        "nerode_classes_H1_to_H5": tuple(nerode_counts),
        "nerode_stable_at_H4": nerode_stable_at_4,
        # Hankel / cut spectra (None when observation is not binary/no-DC)
        "hankel_rank_gf2_L2": hankel_gf2,
        "hankel_rank_q_L2": hankel_q,
        "cut_spectrum_gf2_H3": cut_gf2,
        "cut_spectrum_q_H3": cut_q,
        # causal-state summaries
        "predictive_state_classes_H2": predictive_state_classes,
        "causal_state_count_H2L2": causal_state_count,
        "causal_state_distribution_H2L2": causal_state_distribution,
        "statistical_complexity_bits_H2L2": statistical_complexity,
        "output_history_entropy_H2": history_entropy,
    }
    return features


# ---------------------------------------------------------------------------
# Declared feature groups / combinations used in collision and held-out tests
# ---------------------------------------------------------------------------

FEATURE_GROUPS: dict[str, tuple[str, ...]] = {
    "output_image_entropy_rank": (
        "out_image_size",
        "init_out_histogram",
        "out_entropy_init_bits",
        "out_rank_init_gf2",
        "out_rank_init_q",
        "out_rank_reachable_gf2",
        "out_rank_reachable_q",
        "marginal_histogram_profile_H3",
        "marginal_entropy_profile_H3",
    ),
    "per_time_alphabet": (
        "alpha_profile_H3",
    ),
    "finite_prefix": (
        "trace_support_H3",
        "nerode_classes_H1_to_H5",
        "nerode_stable_at_H4",
    ),
    "hankel_cut": (
        "hankel_rank_gf2_L2",
        "hankel_rank_q_L2",
        "cut_spectrum_gf2_H3",
        "cut_spectrum_q_H3",
    ),
    "causal_state": (
        "predictive_state_classes_H2",
        "causal_state_count_H2L2",
        "causal_state_distribution_H2L2",
        "statistical_complexity_bits_H2L2",
        "output_history_entropy_H2",
    ),
}

_GROUP_NAMES = tuple(FEATURE_GROUPS)

FEATURE_GROUPS["all_cheap_no_prefix"] = tuple(
    key
    for name in ("output_image_entropy_rank", "per_time_alphabet", "hankel_cut", "causal_state")
    for key in FEATURE_GROUPS[name]
)
FEATURE_GROUPS["all_cheap_no_prefix_plus_syntax"] = (
    FEATURE_GROUPS["all_cheap_no_prefix"]
    + ("n_states_syntactic", "reachable_state_count")
)
FEATURE_GROUPS["all_cheap"] = tuple(
    key for name in _GROUP_NAMES for key in FEATURE_GROUPS[name]
)
FEATURE_GROUPS["all_cheap_plus_syntax"] = FEATURE_GROUPS["all_cheap"] + (
    "n_states_syntactic",
    "reachable_state_count",
)
FEATURE_GROUPS["all_cheap_plus_syntax_and_reachable_hist"] = (
    FEATURE_GROUPS["all_cheap_plus_syntax"]
    + ("reachable_out_histogram", "out_entropy_reachable_bits")
)


def feature_vector(features: Mapping[str, Any], group: str) -> tuple:
    """Canonical tuple of feature values for a named group."""
    return tuple(features[name] for name in FEATURE_GROUPS[group])
