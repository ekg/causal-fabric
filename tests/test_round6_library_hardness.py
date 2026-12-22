"""Tests for Round 6 lane 7: complexity of heterogeneous program libraries.

Covers exact 0/1-knapsack reductions for static subset compilation and
bypass-enabled offline caching, the interval-selection characterization,
the explicit CA-catalog tractability bound, the coverage-extension Set Cover
reduction, multi-host placement reductions/relaxation bound, and manifest
reproducibility.
"""

from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction
from itertools import product
from pathlib import Path

import pytest

from experiments.r5b_library import core as lib
from experiments.round6_library_hardness import core as h
from experiments.round6_library_hardness import run_benchmark

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments/round6_library_hardness"
RESULTS_PATH = LANE_DIR / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
NOTES_PATH = LANE_DIR / "notes.md"


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text())


@pytest.fixture(scope="module")
def manifest():
    return json.loads(MANIFEST_PATH.read_text())


@pytest.fixture(scope="module")
def catalog():
    return h.ca_catalog()


# ---------------------------------------------------------------------------
# Manifest / reproducibility
# ---------------------------------------------------------------------------


def test_manifest_hashes_match_committed_files(results, manifest):
    entry = manifest["files"]["results.json"]
    assert entry["bytes"] == RESULTS_PATH.stat().st_size
    assert entry["sha256"] == _sha256_file(RESULTS_PATH)
    for name, digest in manifest["source_files"].items():
        assert digest == _sha256_file(LANE_DIR / name)
    assert manifest["seed"] == run_benchmark.SEED == 20260607
    assert results["meta"]["seed"] == run_benchmark.SEED
    assert results["meta"]["exact_arithmetic"] is True
    assert results["meta"]["no_wall_clock_dependence"] is True


def test_committed_results_reproduce_from_source(results):
    recomputed = run_benchmark._json_safe(run_benchmark.build_results())
    assert results["static_knapsack_reduction"] == recomputed["static_knapsack_reduction"]
    assert results["ca_catalog_tractability"] == recomputed["ca_catalog_tractability"]
    assert results["dynamic_cache"] == recomputed["dynamic_cache"]
    assert results["coverage_set_cover"] == recomputed["coverage_set_cover"]
    assert results["multi_host_placement"] == recomputed["multi_host_placement"]
    assert results["verification_totals"] == recomputed["verification_totals"]


# ---------------------------------------------------------------------------
# Static subset compilation: knapsack reduction and bounds
# ---------------------------------------------------------------------------


def test_static_knapsack_reduction_exhaustive_panel(results):
    total = 0
    for ws in product((1, 2, 3), repeat=3):
        for vs in product((1, 2, 3), repeat=3):
            for cap in range(sum(ws) + 1):
                total += 1
                check = h.static_reduction_check(ws, vs, cap)
                assert check["match"] is True
                assert check["dp_matches_exhaustive"] is True
                source = h.knapsack_exact(ws, vs, cap)
                assert check["source_best_value"] == source["best_value"]
                mapped = h.knapsack_to_static_library(ws, vs, cap)
                assert mapped["table_only_scalar"] - check["optimal_scalar"] == source["best_value"]
                for i, typ in enumerate(mapped["types"]):
                    assert typ["program_storage_bits"] == ws[i]
                    assert typ["table_storage_bits"] == ws[i] + vs[i]
    assert total == 5103
    assert results["static_knapsack_reduction"]["exhaustive_panel"]["instances"] == total
    assert results["static_knapsack_reduction"]["exhaustive_panel"]["reduction_mismatches"] == 0
    assert results["static_knapsack_reduction"]["exhaustive_panel"]["dp_mismatches"] == 0


def test_static_greedy_and_lp_bounds(results):
    panel = results["static_knapsack_reduction"]["exhaustive_panel"]
    assert panel["instances"] == 5103
    assert panel["lp_lower_than_opt_violations"] == 0
    assert panel["greedy_plus_single_1_2_violations"] == 0
    assert panel["min_greedy_opt_ratio"] == "1/3"
    assert panel["max_lp_opt_ratio"] == "2"
    assert panel["greedy_suboptimal_count"] == 223

    # Plain density greedy has no constant guarantee.
    greedy = h.knapsack_greedy_density([1, 10], [10001, 100000], 10)
    plus_single = h.knapsack_greedy_plus_single([1, 10], [10001, 100000], 10)
    exact = h.knapsack_exact([1, 10], [10001, 100000], 10)
    assert greedy["value"] == 10001
    assert exact["best_value"] == 100000
    assert plus_single["value"] == 100000
    assert Fraction(greedy["value"], exact["best_value"]) == Fraction(10001, 100000)

    # Exact LP integrality gap witness ratio 2.
    ws, vs, cap = [1, 2, 3], [1, 1, 3], 2
    lp = h.knapsack_lp_bound(ws, vs, cap)
    opt = h.knapsack_exact(ws, vs, cap)["best_value"]
    assert lp == Fraction(2)
    assert opt == 1
    assert lp / opt == Fraction(2)

    # Greedy plus single item has slack but obeys the 1/2 bound.
    ws, vs, cap = [6, 5, 5], [7, 5, 5], 10
    gp = h.knapsack_greedy_plus_single(ws, vs, cap)["value"]
    ex = h.knapsack_exact(ws, vs, cap)["best_value"]
    assert gp == 7 and ex == 10
    assert 2 * gp >= ex

    # Check the universal inequalities on a small independent sweep.
    for ws in product((1, 2, 3), repeat=2):
        for vs in product((1, 2, 3), repeat=2):
            for cap in range(sum(ws) + 1):
                opt = h.knapsack_exact(ws, vs, cap)["best_value"]
                if opt == 0:
                    continue
                assert h.knapsack_lp_bound(ws, vs, cap) >= opt
                assert 2 * h.knapsack_greedy_plus_single(ws, vs, cap)["value"] >= opt


# ---------------------------------------------------------------------------
# Explicit CA catalog tractability
# ---------------------------------------------------------------------------


def test_ca_catalog_tractability_bound_and_dp_agreement(results, catalog):
    assert [t["id"] for t in catalog] == [
        "W2_A", "W2_B", "W3_A", "W3_B", "W4_A", "W4_B"
    ]
    total_width = sum(t["w"] for t in catalog)
    assert total_width == 18
    assert sum(t["program_storage_bits"] for t in catalog) == 144
    for t in catalog:
        assert t["program_storage_bits"] == 8 * t["w"]
        assert t["program_compile_gates"] == 8 * t["w"]
        assert t["table_storage_bits"] == 4 * (1 << t["w"]) * t["w"]
        assert len(t["rules"]) == t["w"]

    mismatches = 0
    for cap in (None, 0, 16, 48, 96, 144, 200):
        bound = h.ca_static_dp_work_bound(catalog, cap)
        assert bound["capacity_to_width_bound_holds"] is True
        assert bound["program_bits_equal_8_width"] is True
        assert bound["effective_capacity_bits"] <= 8 * total_width
        assert bound["dp_state_count"] == bound["effective_capacity_bits"] + 1
        assert bound["dp_work_upper"] == len(catalog) * bound["dp_state_count"]
        assert bound["dp_work_upper"] <= 9 * total_width * total_width
        if cap is None:
            dp_cap = bound["effective_capacity_bits"]
            ex = lib.enumerate_subsets(
                catalog, [1] * len(catalog), 2, lib.weights(1, 1), None
            )
        else:
            dp_cap = cap
            ex = lib.enumerate_subsets(
                catalog, [1] * len(catalog), 2, lib.weights(1, 1), cap
            )
        dp = lib.subset_knapsack_dp(
            catalog, [1] * len(catalog), 2, lib.weights(1, 1), dp_cap
        )
        if ex["best_scalar_cost"] != dp["cost"]["scalar_cost"]:
            mismatches += 1
    assert mismatches == 0
    b48 = h.ca_static_dp_work_bound(catalog, 48)
    assert b48["dp_state_count"] == 49
    assert b48["dp_work_upper"] == 294
    assert results["ca_catalog_tractability"]["dp_exhaustive_mismatches"] == 0


# ---------------------------------------------------------------------------
# Dynamic cache: interval equivalence and knapsack reduction
# ---------------------------------------------------------------------------


def test_cache_interval_equivalence_panel(results):
    panel = h.cache_interval_panel()
    assert panel["checks"] == 2520
    assert panel["mismatches"] == 0
    witness = panel["bypass_vs_mandatory_witness"]
    assert witness["sequence"] == [0, 1, 0]
    assert witness["capacity_bits"] == 2
    assert witness["bypass_enabled_compile_gates"] == 3
    assert witness["mandatory_insert_compile_gates"] == 4
    assert witness["strictly_better_with_bypass"] is True
    assert witness["bypass_enabled_hits"] == 1
    assert witness["mandatory_insert_hits"] == 0
    assert results["dynamic_cache"]["interval_equivalence_panel"]["mismatches"] == 0

    # Independent spot check: interval solver and cache_dp agree on a sequence
    # with two intervals of one type.
    types = [
        h.abstract_type("A", program_storage_bits=1, table_storage_bits=0, program_compile_gates=5),
        h.abstract_type("B", program_storage_bits=2, table_storage_bits=0, program_compile_gates=2),
    ]
    seq = [0, 1, 0, 1, 0]
    cap = 2
    dp = lib.cache_dp(seq, types, cap)
    itv = h.enumerate_cache_intervals(seq, types, cap)
    assert dp["compile_gates"] == itv["optimal_compile_gates"]
    info = h.cache_intervals(seq, types)
    assert info["baseline_compile_gates"] == 5 + 2 + 5 + 2 + 5
    assert len(info["intervals"]) == 3


def test_cache_knapsack_reduction_panel(results):
    mapped = h.knapsack_to_cache([6, 5, 5], [6, 5, 5], 10)
    assert mapped["sequence"] == [0, 1, 2, 0, 1, 2]
    assert mapped["baseline_compile_gates"] == 32
    assert mapped["expected_compile_gates"] == 32 - 10 == 22
    dp = lib.cache_dp(mapped["sequence"], mapped["types"], 10)
    assert dp["compile_gates"] == 22
    assert h.enumerate_cache_intervals(mapped["sequence"], mapped["types"], 10)[
        "optimal_compile_gates"
    ] == 22

    panel = h.cache_knapsack_panel()
    assert panel["instances"] == 5508
    assert panel["reduction_mismatches"] == 0
    assert panel["interval_dp_mismatches"] == 0
    assert results["dynamic_cache"]["knapsack_reduction_panel"]["instances"] == 5508

    for ws, vs, cap in [
        ([1], [1], 0),
        ([1, 2], [3, 4], 2),
        ([2, 2, 2], [1, 5, 3], 4),
    ]:
        check = h.cache_reduction_check(ws, vs, cap)
        assert check["match"] is True
        assert check["interval_matches_dp"] is True
        expected = 2 * sum(vs) - h.knapsack_exact(ws, vs, cap)["best_value"]
        assert check["cache_dp_compile_gates"] == expected


# ---------------------------------------------------------------------------
# Coverage extension and Set Cover reduction
# ---------------------------------------------------------------------------


def test_coverage_set_cover_reduction(results):
    # Coverable three-element triangle: min cover 2.
    sets = [[0, 1], [1, 2], [0, 2]]
    src = h.set_cover_exact(3, sets)
    assert src["coverable"] is True
    assert src["min_size"] == 2
    mapped = h.set_cover_to_coverage(3, sets)
    assert mapped["penalties"] == [4, 4, 4]
    solved = h.coverage_enumerate_exact(mapped["programs"], mapped["penalties"])
    assert solved["best_cost"] == 2
    check = h.coverage_reduction_check(3, sets)
    assert check["decision_mismatches"] == 0
    assert check["exact_cost_relation_holds"] is True

    # Non-coverable family: every k <= m is rejected.
    no_cover_sets = [[0], [1]]
    src2 = h.set_cover_exact(3, no_cover_sets)
    assert src2["coverable"] is False
    check2 = h.coverage_reduction_check(3, no_cover_sets)
    assert check2["decision_mismatches"] == 0
    assert check2["coverage_best_cost"] > len(no_cover_sets)

    # Cardinality maximum coverage greedy/exact spot check.
    exact_cov = h.max_coverage_exact(mapped["programs"], 3, 1)
    greedy_cov = h.max_coverage_greedy(mapped["programs"], 3, 1)
    assert exact_cov["best_covered"] == 2
    assert greedy_cov["covered"] == 2

    panel = h.coverage_panel()
    assert panel["families_checked"] == 98
    assert panel["decision_mismatches"] == 0
    assert panel["exact_cost_relation_mismatches"] == 0
    assert panel["greedy_max_coverage_checks"] == 392
    assert panel["greedy_ratio_min"] == "1"
    assert float(Fraction(panel["greedy_ratio_min"])) >= 1 - 1 / math.e - 1e-12
    assert results["coverage_set_cover"]["set_cover_reduction_panel"]["decision_mismatches"] == 0


# ---------------------------------------------------------------------------
# Multi-host placement
# ---------------------------------------------------------------------------


def test_placement_h1_and_lower_bound(results):
    h1 = h.placement_h1_panel()
    assert h1["cases"] == 315
    assert h1["mismatches"] == 0
    assert h1["lower_bound_violations"] == 0

    types = h.ca_catalog()[:3]
    check = h.placement_h1_matches_static(types, [2, 1, 0], 24, 2, lib.weights(1, 20))
    assert check["match"] is True
    assert check["lower_bound_valid"] is True
    assert check["placement_scalar"] == check["static_scalar"]

    h2 = h.placement_panel()
    assert h2["cases"] == 24
    assert h2["lower_bound_violations"] == 0
    assert h2["beats_all_local_count"] == 16
    assert h2["beats_host_independent_count"] == 9
    assert h2["max_exact_over_lower_bound"] == "805/141"
    for case in h2["sample_cases"]:
        assert case["exact_scalar"] >= case["relaxed_lower_bound"]
    assert results["multi_host_placement"]["h1_reduction_panel"]["mismatches"] == 0
    assert results["multi_host_placement"]["h2_panel"]["lower_bound_violations"] == 0


# ---------------------------------------------------------------------------
# Scope, ledger and notes
# ---------------------------------------------------------------------------


def test_scope_and_accounting_flags(results):
    assert results["meta"]["exact_arithmetic"] is True
    assert "abstract" in results["meta"]["accounting_model"].lower()
    assert "ca" in results["meta"]["accounting_model"].lower()

    with pytest.raises(ValueError):
        h.abstract_type("bad", program_storage_bits=-1, table_storage_bits=0)
    with pytest.raises(TypeError):
        h.abstract_type("bad", program_storage_bits=1.5, table_storage_bits=0)

    # The abstract static reduction does not coincide with a CA metric type.
    mapped = h.knapsack_to_static_library([2, 3], [5, 7], 3)
    assert mapped["types"][0]["program_storage_bits"] == 2
    assert mapped["types"][0]["w"] == 0
    assert mapped["types"][0]["program_storage_bits"] != 8 * mapped["types"][0]["w"]

    notes = NOTES_PATH.read_text()
    for keyword in (
        "knapsack", "bypass", "Set Cover", "tractability", "explicit",
        "accounting", "folwarczn", "open",
    ):
        assert keyword.lower() in notes.lower()
    lines = CLAIMS_PATH.read_text().strip().splitlines()
    assert lines[0].startswith("id\tclaim\tstatus")
    rows = [line.split("\t") for line in lines[1:] if line.strip()]
    assert len(rows) == 10
    assert all(len(row) == 9 for row in rows)
    ids = {row[0] for row in rows}
    assert ids == {f"L7R6-{i:02d}" for i in range(1, 11)}
    statuses = {row[2] for row in rows}
    assert statuses <= {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
