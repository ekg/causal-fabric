"""Exact tests for the capped n<=5 observability laboratory."""

from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path

import pytest

from experiments.nstc_inaugural.observability_lab.core import (
    BASE_SCHEME, MAX_EVENTS, TARGET_NAMES, assign_ids, canonical_universe,
    enumerate_catalog, key_token, observe, observation_for_schemes,
    permute_universe,
)
from experiments.nstc_inaugural.observability_lab.checker import (
    EXPECTED_COLORED, canonical, covers, obs, strict_relation_count,
    targets, token, valid_poset,
)
from experiments.nstc_inaugural.observability_lab.mutations import run_mutation_suite

LAB = Path(__file__).resolve().parents[1]
DATA = LAB / "data"


@pytest.fixture(scope="session")
def results():
    return json.loads((DATA / "results.json").read_text())


@pytest.fixture(scope="session")
def catalog_json():
    return json.loads((DATA / "catalog.json").read_text())


@pytest.fixture(scope="session")
def blind():
    return json.loads((DATA / "blind_predictions.json").read_text())


def test_cap_and_no_hidden_clock(catalog_json):
    assert MAX_EVENTS == 5
    assert catalog_json["max_n"] == 5
    assumptions = catalog_json["assumptions"]
    assert assumptions["global_clock"] is False
    assert assumptions["spatial_lattice"] is False
    assert assumptions["event_indices_observer_visible"] is False
    assert len(catalog_json["universes"]) == 1724


def test_small_generator_exhaustive_counts():
    # Live generation is limited to n<=4 in tests; n=5 is independently
    # checked from the saved exact catalogue by checker.py.
    small = enumerate_catalog(max_n=4, timeout_seconds=30)
    counts = {n: sum(u.n == n for u in small) for n in range(5)}
    assert counts == {0: 1, 1: 2, 2: 7, 3: 32, 4: 192}
    assert len({canonical_universe(u) for u in small}) == len(small)


def test_saved_catalog_replays_axioms_and_colored_counts(catalog_json):
    counts = {n: 0 for n in range(6)}
    tokens = set()
    for record in catalog_json["universes"]:
        order = record["order"]
        labels = record["labels"]
        assert valid_poset(order, labels)
        key = canonical(order, labels)
        assert token(key) == record["canonical_token"]
        assert record["strict_relations"] == [
            [i, j] for i in range(len(labels)) for j in range(len(labels))
            if i != j and order[i][j]
        ]
        counts[len(labels)] += 1
        tokens.add(record["canonical_token"])
    assert [counts[n] for n in range(6)] == list(EXPECTED_COLORED)
    assert len(tokens) == 1724


def test_canonical_and_observations_ignore_storage_indices(catalog_json):
    # Deterministic nontrivial permutations, including every n=5 case in a
    # sample spread across the catalogue (no random seed or approximation).
    records = catalog_json["universes"]
    selected = [r for r in records if r["n"] <= 3]
    selected += [r for r in records if r["n"] == 4][::31]
    selected += [r for r in records if r["n"] == 5][::149]
    for record in selected:
        from experiments.nstc_inaugural.observability_lab.core import Universe
        u = Universe(
            tuple(tuple(bool(x) for x in row) for row in record["order"]),
            tuple(record["labels"]),
        )
        p = tuple(reversed(range(u.n)))
        v = permute_universe(u, p)
        assert canonical_universe(u) == canonical_universe(v)
        assert observation_for_schemes(u, (BASE_SCHEME,)) == observation_for_schemes(v, (BASE_SCHEME,))


def test_partial_and_final_ambiguity_counts_agree(results):
    by_n = results["base_observability"]["by_n"]
    assert by_n["4"]["fibers"] == 186
    assert by_n["4"]["ambiguous_fibers"] == 6
    assert by_n["4"]["universes_in_ambiguous_fibers"] == 12
    assert by_n["4"]["max_fiber_size"] == 2
    assert by_n["5"]["fibers"] == 1382
    assert by_n["5"]["ambiguous_fibers"] == 104
    assert by_n["5"]["universes_in_ambiguous_fibers"] == 212
    assert by_n["5"]["max_fiber_size"] == 3
    assert results["base_observability"]["fibers"] == 1610


def test_paired_same_event_access_identifies_saved_n5_catalog(results):
    paired = results["base_observability"]["full_identifiability_by_single_scheme"]["paired_past_future"]
    assert paired["fibers"] == 1724
    assert paired["ambiguous_fibers"] == 0
    assert paired["max_fiber_size"] == 1
    extra = results["added_observations"]["single_extra_effects"]["paired_past_future"]
    assert extra["fully_identifies_catalog"] is True
    assert extra["base_ambiguous_fibers_not_fully_resolved"] == 0


def test_blind_predictions_are_exact_and_not_forced_accuracy_theater(results, blind):
    scores = results["blind_scores"]
    assert scores["total_universes_scored"] == 1724
    assert scores["structure"]["forced_minimal_exact_count"] == 1610
    exact = scores["structure"]["forced_minimal_exact_agreement"]
    assert exact["numerator"] == 1610 and exact["denominator"] == 1724
    assert Fraction(exact["numerator"], exact["denominator"]) == Fraction(1610, 1724)
    assert scores["structure"]["forced_minimal_exact_agreement"] != {
        "numerator": 1, "denominator": 1, "exact": "1/1"
    }
    for target in TARGET_NAMES:
        row = scores["targets"][target]
        assert row["invariant_correct"] == row["invariant_covered"]
        assert row["nonidentifiability_reports_sound"] == row["invariant_abstained_nonidentifiable"]
        assert row["forced_minimal_correct"] <= 1724
    assert any(
        row["first_forced_error"] is not None
        for row in scores["targets"].values()
    )
    # Predictions contain hypotheses, not a hidden truth selector.
    for case in blind["cases"]:
        assert "truth_id" not in case
        assert "actual" not in case
        assert len(case["candidate_ids"]) >= 1


def test_counterexamples_are_replayable(results):
    kinds = {w["kind"] for w in results["counterexamples"]}
    assert "fundamental_structure_nonidentifiability" in kinds
    assert "target_nonidentifiability" in kinds
    for witness in results["counterexamples"]:
        if witness["kind"] == "fundamental_structure_nonidentifiability":
            tokens = {
                token(canonical(u["order"], u["labels"]))
                for u in witness["universes"]
            }
            assert len(tokens) == len(witness["universes"])
            # The shared past census is independently reconstructed.
            observations = {
                obs((u["order"], u["labels"]), BASE)
                for u in witness["universes"]
            }
            assert len(observations) == 1
            break


def test_independent_checker_and_mutations_pass(results, catalog_json, blind):
    assert results["independent_checker"]["status"] == "passed"
    assert results["independent_checker"]["blind"]["score_mismatches"] == 0
    assert results["independent_checker"]["added"]["minimum_requirement_mismatches"] == 0
    assert results["adversarial_mutations"]["all_killed"] is True
    assert results["adversarial_mutations"]["survived"] == 0
    # Recompute the mutation suite on loaded, independently parsed artifacts.
    from experiments.nstc_inaugural.observability_lab.core import Universe
    catalog = [
        Universe(
            tuple(tuple(bool(x) for x in r["order"]) for _ in [0]),
            tuple(r["labels"]),
        )
        for r in []  # replaced below; keeps this test's construction explicit
    ]
    for r in catalog_json["universes"]:
        catalog.append(Universe(
            tuple(tuple(bool(x) for x in row) for row in r["order"]),
            tuple(r["labels"]),
        ))
    mutation = run_mutation_suite(tuple(catalog), blind)
    assert mutation["all_killed"] is True
    assert mutation["killed"] == mutation["total"] == 10


def test_result_artifact_hashes(results, catalog_json, blind):
    artifacts = results["artifacts"]
    catalog_bytes = (DATA / "catalog.json").read_bytes()
    blind_bytes = (DATA / "blind_predictions.json").read_bytes()
    assert hashlib.sha256(catalog_bytes).hexdigest() == artifacts["catalog_sha256"]
    assert hashlib.sha256(blind_bytes).hexdigest() == artifacts["blind_predictions_sha256"]