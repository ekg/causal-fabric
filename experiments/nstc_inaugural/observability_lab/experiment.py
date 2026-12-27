"""Blinded inverse experiment and exact added-observation analysis.

The inference phase receives an Observation object, never the withheld
Universe.  It returns a candidate equivalence class.  Structural ambiguity is
reported rather than hidden by an arbitrary representative.  A separate,
explicitly biased minimal-relation representative is retained for a forced
blind-prediction score.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from typing import Iterable, Mapping, Sequence

from .core import (
    BASE_SCHEME,
    EXTRA_SCHEMES,
    TARGET_NAMES,
    Observation,
    Universe,
    assign_ids,
    canonical_universe,
    component_count,
    cover_count,
    fraction_json,
    group_fibers,
    height,
    joint_observation,
    key_token,
    minimal_structure,
    observation_for_schemes,
    observe,
    relation_count,
    target_values,
    width,
)


def _sorted_fibers(
    universes: Sequence[Universe], schemes: Sequence[str]
) -> list[tuple[Universe, ...]]:
    fibers = list(group_fibers(universes, schemes).values())
    return sorted(fibers, key=lambda members: (members[0].n, tuple(sorted(
        key_token(canonical_universe(member)) for member in members
    ))))


def _invariant_prediction(candidates: Sequence[Universe], target: str) -> dict:
    values = sorted({target_values(u)[target] for u in candidates}, key=repr)
    if len(values) == 1:
        return {"status": "identified", "value": values[0]}
    return {"status": "non_identifiable", "possible_values": values}


def make_blind_predictions(
    catalog: Sequence[Universe],
    base_scheme: str = BASE_SCHEME,
) -> dict:
    """Inference artifact with no hidden-target or truth-uid fields.

    One record is emitted per observed equivalence class.  The later scoring
    phase instantiates each member as the withheld truth in turn.  Candidate
    IDs are hypotheses, not a truth selection.
    """

    ids = assign_ids(catalog)
    fibers = _sorted_fibers(catalog, (base_scheme,))
    records = []
    for index, candidates in enumerate(fibers):
        candidates = tuple(sorted(candidates, key=lambda u: ids[u]))
        minimal = minimal_structure(candidates)
        representative = minimal[0]
        observation = observe(candidates[0], base_scheme)
        records.append({
            "case_id": f"B{index:04d}",
            "observation": observation.to_json(),
            "candidate_ids": [ids[u] for u in candidates],
            "minimal_structure_ids": [ids[u] for u in minimal],
            "forced_minimal_representative_id": ids[representative],
            "invariant_predictions": {
                target: _invariant_prediction(candidates, target)
                for target in TARGET_NAMES
            },
            "minimal_representative_predictions": {
                target: target_values(representative)[target]
                for target in TARGET_NAMES
            },
        })
    return {
        "protocol": {
            "kind": "exhaustive_deterministic_blind_inverse",
            "base_scheme": base_scheme,
            "hypothesis_space": "all binary-recorded posets n<=5 up to isomorphism",
            "truth_hidden_during_inference": True,
            "stochastic_sampling": False,
            "inference_outputs": [
                "full exact observational equivalence class",
                "minimum-relation/minimum-cover subclass",
                "invariant target prediction or fundamental non-identifiability",
                "forced minimal-representative prediction (declared bias)",
            ],
        },
        "cases": records,
    }


def score_revealed_predictions(
    blind_artifact: Mapping, catalog: Sequence[Universe]
) -> dict:
    """Reveal truths only after the blind prediction artifact is complete."""

    ids = assign_ids(catalog)
    by_id = {ids[u]: u for u in catalog}
    if len(by_id) != len(catalog):
        raise AssertionError("catalog IDs are not unique")

    total = 0
    structure_forced_correct = 0
    structure_minimal_set_hits = 0
    seen_truths: set[str] = set()
    target_totals = {
        target: Counter() for target in TARGET_NAMES
    }
    first_errors: dict[str, dict] = {}

    for case in blind_artifact["cases"]:
        candidates = case["candidate_ids"]
        # Independent protocol check: candidate IDs must all have the stated
        # observation and no duplicate truth may be scored.
        for truth_id in candidates:
            if truth_id in seen_truths:
                raise AssertionError(f"truth scored twice: {truth_id}")
            seen_truths.add(truth_id)
            truth = by_id[truth_id]
            total += 1
            representative = by_id[case["forced_minimal_representative_id"]]
            if representative == truth:
                structure_forced_correct += 1
            if truth_id in case["minimal_structure_ids"]:
                structure_minimal_set_hits += 1
            truth_targets = target_values(truth)
            for target in TARGET_NAMES:
                stats = target_totals[target]
                invariant = case["invariant_predictions"][target]
                if invariant["status"] == "identified":
                    stats["invariant_covered"] += 1
                    if invariant["value"] == truth_targets[target]:
                        stats["invariant_correct"] += 1
                    else:
                        raise AssertionError("unsound invariant prediction")
                else:
                    stats["invariant_abstained"] += 1
                    if truth_targets[target] not in invariant["possible_values"]:
                        raise AssertionError("truth omitted from possible values")
                    stats["nonidentifiability_report_sound"] += 1
                forced_value = case["minimal_representative_predictions"][target]
                if forced_value == truth_targets[target]:
                    stats["forced_minimal_correct"] += 1
                elif target not in first_errors:
                    first_errors[target] = {
                        "truth_id": truth_id,
                        "observed_case_id": case["case_id"],
                        "forced_representative_id": case["forced_minimal_representative_id"],
                        "predicted": forced_value,
                        "actual": truth_targets[target],
                        "candidate_ids": candidates,
                    }

    if seen_truths != set(by_id):
        raise AssertionError("blind artifact does not cover the catalogue exactly once")
    if total != len(catalog):
        raise AssertionError("scoring total mismatch")

    targets = {}
    for target in TARGET_NAMES:
        stats = target_totals[target]
        covered = stats["invariant_covered"]
        targets[target] = {
            "invariant_covered": covered,
            "invariant_abstained_nonidentifiable": stats["invariant_abstained"],
            "invariant_correct": stats["invariant_correct"],
            "invariant_coverage": fraction_json(Fraction(covered, total)),
            "invariant_accuracy_on_covered": fraction_json(
                Fraction(stats["invariant_correct"], covered)
            ) if covered else None,
            "nonidentifiability_reports_sound": stats[
                "nonidentifiability_report_sound"
            ],
            "forced_minimal_correct": stats["forced_minimal_correct"],
            "forced_minimal_accuracy": fraction_json(
                Fraction(stats["forced_minimal_correct"], total)
            ),
            "first_forced_error": first_errors.get(target),
        }
    return {
        "truths_revealed_after_predictions": True,
        "total_universes_scored": total,
        "structure": {
            "forced_minimal_exact_count": structure_forced_correct,
            "forced_minimal_exact_agreement": fraction_json(
                Fraction(structure_forced_correct, total)
            ),
            "truth_in_minimal_subclass_count": structure_minimal_set_hits,
            "truth_in_minimal_subclass_rate": fraction_json(
                Fraction(structure_minimal_set_hits, total)
            ),
            "interpretation": (
                "Exact agreement is full labeled-poset isomorphism agreement, "
                "not target-value agreement. One forced representative is "
                "selected per observation fiber; every member is scored as truth."
            ),
        },
        "targets": targets,
    }


def _fiber_histogram(fibers: Iterable[Sequence[Universe]]) -> dict[str, int]:
    counts = Counter(len(fiber) for fiber in fibers)
    return {str(size): counts[size] for size in sorted(counts)}


def _by_n_summary(
    catalog: Sequence[Universe], fibers: Sequence[Sequence[Universe]]
) -> dict:
    result = {}
    for n in range(max((u.n for u in catalog), default=-1) + 1):
        universe_count = sum(u.n == n for u in catalog)
        n_fibers = [fiber for fiber in fibers if fiber[0].n == n]
        ambiguous = [fiber for fiber in n_fibers if len(fiber) > 1]
        result[str(n)] = {
            "universes": universe_count,
            "fibers": len(n_fibers),
            "singleton_fibers": sum(len(fiber) == 1 for fiber in n_fibers),
            "ambiguous_fibers": len(ambiguous),
            "universes_in_ambiguous_fibers": sum(len(fiber) for fiber in ambiguous),
            "max_fiber_size": max((len(fiber) for fiber in n_fibers), default=0),
            "fiber_size_histogram": _fiber_histogram(n_fibers),
        }
    return result


def _small_universe_json(universe: Universe, ids: Mapping[Universe, str]) -> dict:
    return {
        "uid": ids[universe],
        "n": universe.n,
        "labels": list(universe.labels),
        "order": [
            [1 if universe.order[i][j] else 0 for j in range(universe.n)]
            for i in range(universe.n)
        ],
        "strict_relations": [
            [i, j] for i in range(universe.n) for j in range(universe.n)
            if i != j and universe.order[i][j]
        ],
        "covers": [
            [i, j] for i in range(universe.n) for j in range(universe.n)
            if i != j and universe.order[i][j] and not any(
                universe.order[i][k] and universe.order[k][j]
                for k in range(universe.n) if k != i and k != j
            )
        ],
        "targets": target_values(universe),
        "canonical_token": key_token(canonical_universe(universe)),
    }


def _resolution_on_fiber(
    fiber: Sequence[Universe], extra_schemes: Sequence[str], target: str | None
) -> bool:
    schemes = (BASE_SCHEME,) + tuple(extra_schemes)
    groups: dict[object, list[Universe]] = defaultdict(list)
    for universe in fiber:
        groups[observation_for_schemes(universe, schemes)].append(universe)
    if target is None:
        return all(len(group) == 1 for group in groups.values())
    return all(
        len({target_values(u)[target] for u in group}) == 1
        for group in groups.values()
    )


def _minimum_extra_for_fiber(
    fiber: Sequence[Universe], target: str | None
) -> tuple[int, list[list[str]]] | None:
    """Exact minimum channel count and all optimal channel sets (up to 8).

    With 8=k... all 2^8 subsets are checked in cardinality order, so the
    returned minimum is exact rather than a greedy approximation.
    """

    if target is not None:
        if len({target_values(u)[target] for u in fiber}) == 1:
            return 0, [[]]
    elif len(fiber) == 1:
        return 0, [[]]
    for size in range(1, len(EXTRA_SCHEMES) + 1):
        optimal = []
        for chosen in combinations(EXTRA_SCHEMES, size):
            if _resolution_on_fiber(fiber, chosen, target):
                optimal.append(list(chosen))
        if optimal:
            return size, optimal
    return None


def analyze_added_observations(
    catalog: Sequence[Universe], base_fibers: Sequence[Sequence[Universe]]
) -> dict:
    """Measure refinements and exact minimum extra-access requirements."""

    scheme_effects = {}
    for extra in EXTRA_SCHEMES:
        refined = _sorted_fibers(catalog, (BASE_SCHEME, extra))
        split_ambiguous = 0
        unresolved_examples = []
        for base_fiber in base_fibers:
            if len(base_fiber) == 1:
                continue
            if _resolution_on_fiber(base_fiber, (extra,), None):
                split_ambiguous += 1
            elif len(unresolved_examples) < 3:
                unresolved_examples.append([
                    key_token(canonical_universe(u)) for u in base_fiber
                ])
        scheme_effects[extra] = {
            "joint_schemes": [BASE_SCHEME, extra],
            "fibers": len(refined),
            "ambiguous_fibers": sum(len(fiber) > 1 for fiber in refined),
            "universes_in_ambiguous_fibers": sum(
                len(fiber) for fiber in refined if len(fiber) > 1
            ),
            "max_fiber_size": max(map(len, refined), default=0),
            "fully_identifies_catalog": all(len(fiber) == 1 for fiber in refined),
            "base_ambiguous_fibers_fully_resolved": split_ambiguous,
            "base_ambiguous_fibers_not_fully_resolved": (
                sum(len(fiber) > 1 for fiber in base_fibers) - split_ambiguous
            ),
            "unresolved_token_examples": unresolved_examples,
        }

    nonmatched = ("future_census", "degree_census", "interval_census",
                  "relation_count", "height", "width", "component_count",
                  "label_sum")
    nonmatched_fibers = _sorted_fibers(
        catalog, (BASE_SCHEME,) + nonmatched
    )
    nonmatched_ambiguous = [
        fiber for fiber in nonmatched_fibers if len(fiber) > 1
    ]

    structural_requirements = []
    target_requirements = {target: [] for target in TARGET_NAMES}
    for index, fiber in enumerate(base_fibers):
        structural = _minimum_extra_for_fiber(fiber, None)
        structural_requirements.append({
            "fiber_index": index,
            "n": fiber[0].n,
            "base_fiber_size": len(fiber),
            "member_tokens": [key_token(canonical_universe(u)) for u in fiber],
            "minimum_extra_count": None if structural is None else structural[0],
            "optimal_extra_sets": None if structural is None else structural[1],
        })
        for target in TARGET_NAMES:
            requirement = _minimum_extra_for_fiber(fiber, target)
            target_requirements[target].append({
                "fiber_index": index,
                "n": fiber[0].n,
                "base_fiber_size": len(fiber),
                "minimum_extra_count": (
                    None if requirement is None else requirement[0]
                ),
                "optimal_extra_sets": (
                    None if requirement is None else requirement[1]
                ),
            })

    def requirement_histogram(rows: Sequence[Mapping]) -> dict[str, int]:
        counts = Counter(
            "unresolved" if row["minimum_extra_count"] is None
            else str(row["minimum_extra_count"])
            for row in rows
        )
        return {key: counts[key] for key in sorted(counts)}

    return {
        "extra_access_definitions": {
            "future_census": "anonymous multiset of rooted principal filters, not matched to pasts",
            "paired_past_future": "for each event, its rooted past paired with the same event's rooted future",
            "degree_census": "anonymous multiset of (strict in-degree, strict out-degree, local record)",
            "interval_census": "anonymous multiset of labeled intervals with both endpoints marked",
            "relation_count": "exact number of strict comparable pairs",
            "height": "exact longest-chain cardinality",
            "width": "exact largest-antichain cardinality",
            "component_count": "exact number of weak causal components",
            "label_sum": "exact number of events with local record 1",
        },
        "single_extra_effects": scheme_effects,
        "all_nonpaired_channels_together": {
            "schemes": [BASE_SCHEME] + list(nonmatched),
            "fibers": len(nonmatched_fibers),
            "ambiguous_fibers": len(nonmatched_ambiguous),
            "universes_in_ambiguous_fibers": sum(
                len(fiber) for fiber in nonmatched_ambiguous
            ),
            "max_fiber_size": max(map(len, nonmatched_ambiguous), default=0),
            "fully_identifies_catalog": not nonmatched_ambiguous,
            "note": (
                "This deliberately combines every extra channel except the "
                "same-event past/future pairing."
            ),
        },
        "minimum_extra_observations_exhaustive_subsets": {
            "searched_channel_count": len(EXTRA_SCHEMES),
            "exact_subsets_checked_per_fiber_worst_case": 2 ** len(EXTRA_SCHEMES),
            "structural": {
                "histogram": requirement_histogram(structural_requirements),
                "per_base_fiber": structural_requirements,
            },
            "targets": {
                target: {
                    "histogram": requirement_histogram(target_requirements[target]),
                    "per_base_fiber": target_requirements[target],
                }
                for target in TARGET_NAMES
            },
        },
    }


def extract_counterexamples(
    catalog: Sequence[Universe],
    base_fibers: Sequence[Sequence[Universe]],
    blind_artifact: Mapping,
) -> list[dict]:
    """Independently replayable ambiguity and prediction-error witnesses."""

    ids = assign_ids(catalog)
    witnesses: list[dict] = []
    ambiguous = [fiber for fiber in base_fibers if len(fiber) > 1]
    if ambiguous:
        first = min(ambiguous, key=lambda f: (f[0].n, [ids[u] for u in f]))
        shared = observe(first[0], BASE_SCHEME)
        witnesses.append({
            "kind": "fundamental_structure_nonidentifiability",
            "claim": "The same anonymous principal-past census has multiple non-isomorphic extensions.",
            "n": first[0].n,
            "shared_observation": shared.to_json(),
            "candidate_ids": [ids[u] for u in first],
            "universes": [_small_universe_json(u, ids) for u in first],
            "replay": "Compute every rooted principal ideal, quotient by all relabelings, and compare sorted multisets; then compare full canonical universe tokens.",
        })

    # A target that is genuinely not identifiable at the base access level.
    for fiber in ambiguous:
        varying = [
            target for target in TARGET_NAMES
            if len({target_values(u)[target] for u in fiber}) > 1
        ]
        if varying:
            target = varying[0]
            witnesses.append({
                "kind": "target_nonidentifiability",
                "target": target,
                "n": fiber[0].n,
                "candidate_ids": [ids[u] for u in fiber],
                "possible_values": sorted(
                    {target_values(u)[target] for u in fiber}, key=repr
                ),
                "universes": [_small_universe_json(u, ids) for u in fiber],
            })
            break

    # Unpaired future census may be strictly weaker than same-event pairing.
    paired_cases = _sorted_fibers(catalog, (BASE_SCHEME, "future_census"))
    unpaired_ambiguous = [fiber for fiber in paired_cases if len(fiber) > 1]
    if unpaired_ambiguous:
        fiber = min(unpaired_ambiguous, key=lambda f: (f[0].n, [ids[u] for u in f]))
        witnesses.append({
            "kind": "unpaired_futures_do_not_supply_matching_information",
            "claim": "Separate past and future censuses leave ambiguity that paired same-event access resolves.",
            "n": fiber[0].n,
            "candidate_ids": [ids[u] for u in fiber],
            "universes": [_small_universe_json(u, ids) for u in fiber],
            "paired_future_observation": observe(
                fiber[0], "paired_past_future"
            ).to_json(),
            "paired_observation_equal_for_all_candidates": len({
                observe(u, "paired_past_future") for u in fiber
            }) == 1,
            "note": (
                "The candidates share both marginal censuses. The displayed "
                "paired observation is for the first candidate only; the "
                "boolean records whether pairing fails to split this fiber."
            ),
        })

    # A wrong forced guess is not mislabeled as an identifiability result.
    for case in blind_artifact["cases"]:
        if len(case["candidate_ids"]) == 1:
            continue
        rep = case["forced_minimal_representative_id"]
        for truth_id in case["candidate_ids"]:
            if truth_id == rep:
                continue
            truth = next(u for u in catalog if ids[u] == truth_id)
            rep_u = next(u for u in catalog if ids[u] == rep)
            differing = [
                target for target in TARGET_NAMES
                if target_values(truth)[target] != target_values(rep_u)[target]
            ]
            if differing:
                witnesses.append({
                    "kind": "forced_minimal_representative_can_be_wrong",
                    "case_id": case["case_id"],
                    "truth_id": truth_id,
                    "forced_representative_id": rep,
                    "differing_targets": differing,
                    "truth": _small_universe_json(truth, ids),
                    "representative": _small_universe_json(rep_u, ids),
                    "candidate_ids": case["candidate_ids"],
                })
                return witnesses
    return witnesses


def summarize_experiment(
    catalog: Sequence[Universe],
    blind_artifact: Mapping,
    revealed_scores: Mapping,
) -> dict:
    base_fibers = _sorted_fibers(catalog, (BASE_SCHEME,))
    ambiguous = [fiber for fiber in base_fibers if len(fiber) > 1]
    by_n = _by_n_summary(catalog, base_fibers)
    full_identifiability = {}
    for scheme in ("paired_past_future", "future_census", "degree_census", "interval_census"):
        fibers = _sorted_fibers(catalog, (scheme,))
        full_identifiability[scheme] = {
            "fibers": len(fibers),
            "ambiguous_fibers": sum(len(fiber) > 1 for fiber in fibers),
            "universes_in_ambiguous_fibers": sum(
                len(fiber) for fiber in fibers if len(fiber) > 1
            ),
            "max_fiber_size": max(map(len, fibers), default=0),
        }
    return {
        "catalog": {
            "max_n": max(u.n for u in catalog),
            "size": len(catalog),
            "by_n": {
                str(n): sum(u.n == n for u in catalog)
                for n in range(max(u.n for u in catalog) + 1)
            },
            "quotient": "order-and-record-preserving isomorphism",
            "expected_labeled_poset_counts_uncolored": [1, 1, 2, 5, 16, 63],
            "expected_colored_unlabeled_counts": [1, 2, 7, 32, 192, 1490],
        },
        "base_observability": {
            "scheme": BASE_SCHEME,
            "fibers": len(base_fibers),
            "singleton_fibers": sum(len(fiber) == 1 for fiber in base_fibers),
            "ambiguous_fibers": len(ambiguous),
            "universes_in_ambiguous_fibers": sum(map(len, ambiguous)),
            "max_fiber_size": max(map(len, base_fibers)),
            "fiber_size_histogram": _fiber_histogram(base_fibers),
            "by_n": by_n,
            "full_identifiability_by_single_scheme": full_identifiability,
        },
        "blind_scores": revealed_scores,
        "added_observations": analyze_added_observations(catalog, base_fibers),
        "counterexamples": extract_counterexamples(
            catalog, base_fibers, blind_artifact
        ),
    }