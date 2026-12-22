"""Tests for Round 5B lane 7: heterogeneous program-library economics.

Covers exact compiled-program/table metric verification against the Round 3/4
CA conventions, homogeneous threshold formulas, exact subset-compilation and
knapsack agreement, partial-library witnesses, dynamic cache replacement
(including an independent brute-force check of the offline DP and weighted
Belady counterexamples), multi-host placement witnesses, and manifest
integrity.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

import pytest

from experiments.contextual_use import core as ca
from experiments.r5b_library import core as lib
from experiments.r5b_library import run_benchmark

ROOT = Path(__file__).resolve().parents[1]
RESULTS_PATH = ROOT / "experiments/r5b_library/results.json"
MANIFEST_PATH = ROOT / "experiments/r5b_library/manifest.json"
CLAIMS_PATH = ROOT / "experiments/r5b_library/claims.tsv"
NOTES_PATH = ROOT / "experiments/r5b_library/notes.md"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text())


@pytest.fixture(scope="module")
def manifest():
    return json.loads(MANIFEST_PATH.read_text())


@pytest.fixture(scope="module")
def catalog():
    return run_benchmark._catalog()


# ---------------------------------------------------------------------------
# Manifest / reproducibility
# ---------------------------------------------------------------------------


def test_manifest_hashes_match_committed_files(results, manifest):
    entry = manifest["files"]["results.json"]
    assert entry["bytes"] == RESULTS_PATH.stat().st_size
    assert entry["sha256"] == _sha256_file(RESULTS_PATH)
    for name, digest in manifest["source_files"].items():
        assert digest == _sha256_file(RUN_BENCHMARK_DIR / name)
    assert manifest["seed"] == run_benchmark.SEED
    assert results["meta"]["seed"] == run_benchmark.SEED
    assert results["meta"]["no_asymptotic_claims"] is True


RUN_BENCHMARK_DIR = ROOT / "experiments/r5b_library"


def test_committed_results_reproduce_from_source(results, catalog):
    metric = run_benchmark._json_safe(run_benchmark._metric_verification(catalog))
    homogeneous = run_benchmark._json_safe(run_benchmark._homogeneous_section(catalog))
    static = run_benchmark._json_safe(run_benchmark._static_section(catalog))
    cache = run_benchmark._json_safe(run_benchmark._dynamic_cache_section(catalog))
    placement = run_benchmark._json_safe(run_benchmark._placement_section(catalog))

    assert results["metric_verification"] == metric
    assert results["homogeneous_thresholds"] == homogeneous
    assert results["static_library_panels"] == static
    assert results["dynamic_cache"] == cache
    assert results["multi_host_placement"] == placement


# ---------------------------------------------------------------------------
# Exact CA program/table metrics
# ---------------------------------------------------------------------------


def test_compiled_program_and_table_metrics_match_exact_semantics(catalog, results):
    total_entries = 0
    for typ in catalog:
        ver = lib.verify_compiled_program(typ["w"], typ["rules"])
        assert ver["ok"] and ver["mismatches"] == 0
        total_entries += ver["entries_checked"]
        assert ver["entries_checked"] == 4 * (1 << typ["w"])
        entries = 4 * (1 << typ["w"])
        assert typ["table_entries"] == entries
        assert typ["table_storage_bits"] == entries * typ["w"]
        assert typ["table_compile_gates"] == entries * typ["w"]
        assert typ["program_storage_bits"] == 8 * typ["w"]
        assert typ["program_compile_gates"] == 8 * typ["w"]
        assert typ["program_runtime_gate_evals_per_step"] == typ["w"]
        assert typ["state_bits"] == typ["w"]
        full = ca.cost_full_state(typ["w"], 0)
        assert full["full_transition_entries"] == typ["table_entries"]
        assert full["full_transition_bits"] == typ["table_storage_bits"]
        assert full["preprocessing_cell_evals_if_full_table"] == typ["table_compile_gates"]
        assert full["runtime_table_lookups_per_step"] == 1
        assert full["runtime_on_the_fly_cell_evals_per_step"] == typ["program_runtime_gate_evals_per_step"]
    assert total_entries == 224
    assert results["metric_verification"]["ok"] is True
    assert results["verification_global"]["compiled_program_mismatches"] == 0


# ---------------------------------------------------------------------------
# Homogeneous thresholds
# ---------------------------------------------------------------------------


def test_homogeneous_threshold_formula_exact(catalog):
    for typ in catalog:
        for preset, (lam, mu) in lib.WEIGHT_PRESETS.items():
            for h in (1, 2, 3, 4):
                th = lib.single_type_threshold(typ, h, lib.weights(lam, mu))
                for n in range(1, 16):
                    table = lib.design_cost([typ], [n], [], h, lib.weights(lam, mu))
                    shared = lib.design_cost([typ], [n], [0], h, lib.weights(lam, mu))
                    actual = shared["scalar_cost"] < table["scalar_cost"]
                    predicted = (
                        th["scalar_min_n_strict"] is not None
                        and n >= th["scalar_min_n_strict"]
                    )
                    assert actual == predicted
                    # Storage-only and compile-only strict crossovers.
                    assert (shared["program_storage_bits"] < table["table_storage_bits"]) == (
                        n >= th["storage_only_min_n"]
                    )
                    assert (shared["compile_gates"] < table["compile_gates"]) == (
                        n >= th["compile_only_min_n"]
                    )
                    if th["scalar_tie_n"] == n:
                        assert shared["scalar_cost"] == table["scalar_cost"]


def test_threshold_tie_and_runtime_weight_boundaries(catalog):
    by_id = {t["id"]: t for t in catalog}
    w2 = by_id["W2_A"]
    # mu = 16 gives exact tie at n=1 for w=2, h=2, lambda=1.
    th = lib.single_type_threshold(w2, 2, lib.weights(1, 16))
    assert th["num_constant"] == 32
    assert th["denominator_per_copy"] == 32
    assert th["scalar_tie_n"] == 1
    assert th["scalar_min_n_strict"] == 2
    table = lib.design_cost([w2], [1], [], 2, lib.weights(1, 16))
    shared = lib.design_cost([w2], [1], [0], 2, lib.weights(1, 16))
    assert shared["scalar_cost"] == table["scalar_cost"]
    table2 = lib.design_cost([w2], [2], [], 2, lib.weights(1, 16))
    shared2 = lib.design_cost([w2], [2], [0], 2, lib.weights(1, 16))
    assert shared2["scalar_cost"] < table2["scalar_cost"]

    # Exact critical runtime weight mu_crit for n copies, lambda=1, h=2.
    expected = {
        ("W2_A", 1): Fraction(16),
        ("W2_A", 2): Fraction(24),
        ("W2_A", 4): Fraction(28),
        ("W2_A", 8): Fraction(30),
        ("W3_A", 1): Fraction(36),
        ("W3_A", 2): Fraction(42),
        ("W3_A", 4): Fraction(45),
        ("W3_A", 8): Fraction(93, 2),
        ("W4_A", 1): Fraction(224, 3),
        ("W4_A", 2): Fraction(80),
        ("W4_A", 4): Fraction(248, 3),
        ("W4_A", 8): Fraction(84),
    }
    for (tid, n), mu_crit in expected.items():
        typ = by_id[tid]
        t = typ["table_storage_bits"]
        b = typ["table_compile_gates"]
        p = typ["program_storage_bits"]
        q = typ["program_compile_gates"]
        g = typ["program_runtime_gate_evals_per_step"]
        got = Fraction(n * (t + b) - (p + q), n * 2 * (g - 1))
        assert got == mu_crit
        # At mu_crit shared and table scalar costs tie; one unit below
        # shared is cheaper, one unit above table is cheaper.
        const = p + q - n * (t + b)
        slope = n * 2 * (g - 1)
        assert const + mu_crit * slope == 0
        assert const + (mu_crit - 1) * slope < 0
        assert const + (mu_crit + 1) * slope > 0


# ---------------------------------------------------------------------------
# Static subset compilation / library placement
# ---------------------------------------------------------------------------


def test_partial_library_witnesses_exact(catalog, results):
    by_id = {t["id"]: t for t in catalog}
    types = [by_id["W2_A"], by_id["W3_A"], by_id["W4_A"]]
    mults = [1, 6, 3]

    def get_witness(name):
        rows = [w for w in results["static_library_panels"]["witnesses"] if w["name"] == name]
        assert len(rows) == 1
        return rows[0]["analysis"]

    # No capacity, runtime_moderate: only W2 (n=1) has positive delta.
    a = get_witness("partial_beats_no_capacity_runtime_moderate")
    assert [d["delta_scalar_cost"] for d in a["deltas"]] == [8, -624, -1112]
    assert a["partial_library_optimum"]["compiled_indices"] == [1, 2]
    assert a["table_only"]["scalar_cost"] == 3184
    assert a["full_library"]["scalar_cost"] == 1456
    assert a["partial_library_optimum"]["scalar_cost"] == 1448
    assert a["full_library_feasible"] is True
    assert a["partial_beats_all_or_none"] is True
    assert a["homogeneous_group_sharing"]["compiled_indices"] == [1, 2]
    assert a["partial_equals_homogeneous_group"] is True

    # Full feasible, same population: partial beats the feasible full library.
    d = get_witness("partial_beats_full_feasible_runtime_moderate")
    assert d["full_library_feasible"] is True
    assert d["partial_library_optimum"]["scalar_cost"] == 1448
    assert d["full_library"]["scalar_cost"] == 1456
    assert d["partial_beats_full_library_scalar"] is True

    # Capacity 48, balanced: full infeasible; optimal knapsack {W2, W4}.
    b = get_witness("partial_capacity_binds_balanced_cap48")
    assert b["full_library_feasible"] is False
    assert b["partial_library_optimum"]["compiled_indices"] == [0, 2]
    assert b["table_only"]["scalar_cost"] == 2804
    assert b["partial_library_optimum"]["scalar_cost"] == 1320
    assert b["partial_library_optimum"]["program_storage_bits"] == 48
    assert b["homogeneous_group_feasible"] is False
    assert b["partial_beats_all_or_none"] is True
    assert b["dp_cross_check"]["matches_exhaustive_scalar"] is True
    # All 8 subset rows are present and the optimal scalar is the minimum
    # among feasible rows.
    rows = b["subset_rows"]
    assert len(rows) == 8
    feasible = [r for r in rows if r["feasible"]]
    assert min(r["scalar_cost"] for r in feasible) == 1320
    assert sorted(r["compiled_indices"] for r in rows if r["feasible"] and r["scalar_cost"] == 1320) == [[0, 2]]

    # Direct verification of the subset decomposition:
    # scalar(S) = scalar(empty) + sum_{i in S} delta_i.
    for mask in range(1 << 3):
        idxs = [i for i in range(3) if (mask >> i) & 1]
        cost = lib.design_cost(types, mults, idxs, 2, lib.weights(1, 1), capacity=48)
        tv = lib.delta_components(types, mults, 2, lib.weights(1, 1))
        expected = b["table_only"]["scalar_cost"] + sum(
            tv[i]["delta_scalar_cost"] for i in idxs
        )
        assert cost["scalar_cost"] == expected


def test_subset_knapsack_dp_matches_exhaustive(catalog):
    by_id = {t["id"]: t for t in catalog}
    types = [by_id["W2_A"], by_id["W3_A"], by_id["W4_A"]]
    cases = [
        ([1, 6, 3], 48, (1, 1)),
        ([1, 6, 3], 56, (1, 1)),
        ([1, 6, 3], 72, (1, 20)),
        ([4, 2, 5], 40, (1, 20)),
        ([2, 7, 1], 32, (1, 80)),
        ([1, 1, 8], 16, (1, 1)),
    ]
    for mults, cap, (lam, mu) in cases:
        ex = lib.enumerate_subsets(types, mults, 2, lib.weights(lam, mu), cap)
        dp = lib.subset_knapsack_dp(types, mults, 2, lib.weights(lam, mu), cap)
        assert dp["cost"]["scalar_cost"] == ex["best_scalar_cost"]
        assert dp["predicted_scalar_cost"] == ex["best_scalar_cost"]
        assert dp["cost"]["scalar_cost"] <= lib.design_cost(
            types, mults, [], 2, lib.weights(lam, mu), cap
        )["scalar_cost"]


def test_two_type_grid_closed_form(catalog, results):
    grid = results["static_library_panels"]["two_type_threshold_grid"]
    assert grid["grid_points"] == 384
    assert grid["prediction_mismatches"] == 0
    by_id = {t["id"]: t for t in catalog}
    types = [by_id["W2_A"], by_id["W3_A"]]

    def find_cell(preset, cap, mults):
        rows = [
            c for c in grid["cells"]
            if c["preset"] == preset and c["capacity_bits"] == cap
            and c["multiplicities"] == mults
        ]
        assert len(rows) == 1
        return rows[0]

    c = find_cell("runtime_moderate", None, [1, 1])
    assert c["optimal_compiled_indices"] == [1]
    assert c["scalar_partial_optimum"] == 277
    assert c["scalar_full_library"] == 285
    assert c["scalar_table_only"] == 341
    c2 = find_cell("runtime_moderate", None, [2, 1])
    assert c2["optimal_compiled_indices"] == [0, 1]
    assert c2["regime"] == "full_library"
    c3 = find_cell("runtime_moderate", 16, [1, 1])
    assert c3["optimal_compiled_indices"] == []
    assert c3["regime"] == "table_only"
    c4 = find_cell("runtime_moderate", 16, [2, 1])
    assert c4["optimal_compiled_indices"] == [0]
    assert c4["regime"] == "partial"

    # Independent grid verification against the closed-form delta criterion.
    for preset, (lam, mu) in [("balanced", (1, 1)), ("runtime_moderate", (1, 20))]:
        w = lib.weights(lam, mu)
        for cap in (None, 16, 40):
            for n1 in range(1, 9):
                for n2 in range(1, 9):
                    mults = [n1, n2]
                    an = lib.analyze_population(
                        types, mults, 2, w, capacity=cap, include_rows=False
                    )
                    d = lib.delta_components(types, mults, 2, w)
                    feasible = []
                    for mask in range(4):
                        idxs = [i for i in range(2) if (mask >> i) & 1]
                        used = sum(types[i]["program_storage_bits"] for i in idxs)
                        if cap is not None and used > cap:
                            continue
                        value = sum(d[i]["delta_scalar_cost"] for i in idxs)
                        feasible.append((value, mask))
                    best_delta = min(v for v, _ in feasible)
                    expected_masks = sorted(m for v, m in feasible if v == best_delta)
                    expected_scalar = an["table_only"]["scalar_cost"] + best_delta
                    assert an["partial_library_optimum"]["scalar_cost"] == expected_scalar
                    assert an["optimal_masks"] == expected_masks


def test_static_seeded_panel_aggregates_consistent(results):
    panel = results["static_library_panels"]["seeded_population_panel"]
    assert panel["populations"] == 120
    for preset, stats in panel["aggregate_by_preset"].items():
        assert stats["populations"] == 120
        assert sum(stats["regime_counts"].values()) == 120
        assert stats["full_library_feasible"] + stats["full_library_infeasible"] == 120
        assert stats["homogeneous_group_feasible"] + stats["homogeneous_group_infeasible"] == 120
        assert stats["partial_beats_all_or_none"] <= stats["partial_beats_table_only"]
        # Unconstrained per-type optimum cannot be strictly beaten in scalar
        # cost, only made infeasible by the capacity constraint.
        assert stats["partial_beats_homogeneous_group_scalar"] == 0
    assert results["verification_global"]["static_dp_mismatches"] == 0
    assert results["verification_global"]["two_type_prediction_mismatches"] == 0


# ---------------------------------------------------------------------------
# Dynamic cache replacement
# ---------------------------------------------------------------------------


def _brute_cache_min(seq, types, capacity, mandatory_insert=False):
    """Independent exhaustive enumeration of every feasible action path."""
    p = [t["program_storage_bits"] for t in types]
    q = [t["program_compile_gates"] for t in types]
    m = len(types)

    def mask_weight(mask):
        return sum(p[i] for i in range(m) if (mask >> i) & 1)

    def rec(t, mask):
        if t == len(seq):
            return 0
        req = seq[t]
        bit = 1 << req
        if mask & bit:
            return rec(t + 1, mask)
        best = None if mandatory_insert and p[req] <= capacity else q[req] + rec(t + 1, mask)
        if p[req] <= capacity:
            room = capacity - p[req]
            sub = mask
            while True:
                if mask_weight(sub) <= room:
                    cand = q[req] + rec(t + 1, sub | bit)
                    if best is None or cand < best:
                        best = cand
                if sub == 0:
                    break
                sub = (sub - 1) & mask
        return best

    return rec(0, 0)


def test_cache_dp_matches_independent_brute_force(catalog):
    by_id = {t["id"]: t for t in catalog}
    types = [by_id["W2_A"], by_id["W3_A"], by_id["W4_A"]]
    capacities = [0, 16, 24, 32, 40, 48, 56]
    for L in range(1, 5):
        for tup in product(range(3), repeat=L):
            seq = list(tup)
            for cap in capacities:
                dp = lib.cache_dp(seq, types, cap)
                brute = _brute_cache_min(seq, types, cap)
                assert dp["compile_gates"] == brute
                mand_dp = lib.cache_mandatory_insert_dp(seq, types, cap)
                mand_brute = _brute_cache_min(seq, types, cap, mandatory_insert=True)
                assert mand_dp["compile_gates"] == mand_brute
                assert dp["compile_gates"] <= mand_dp["compile_gates"]


def test_cache_capacity_frontier_and_price_intervals(catalog, results):
    by_id = {t["id"]: t for t in catalog}
    types = [by_id["W2_A"], by_id["W3_A"], by_id["W4_A"]]
    dc = results["dynamic_cache"]
    long_cycle = [w for w in dc["witness_sequences"] if w["name"] == "long_cycle"][0]
    expected_caps = [0, 16, 24, 32, 40, 48, 56, 72]
    expected_compile = [200, 152, 152, 152, 104, 104, 104, 72]
    assert [r["capacity_bits"] for r in long_cycle["frontier"]["rows"]] == expected_caps
    assert [r["compile_gates"] for r in long_cycle["frontier"]["rows"]] == expected_compile
    intervals = {
        r["capacity_bits"]: r for r in long_cycle["frontier"]["storage_price_intervals"]
    }
    assert intervals[0]["sigma_lower"] == "3"
    assert intervals[16]["sigma_lower"] == "2" and intervals[16]["sigma_upper"] == "3"
    assert intervals[40]["sigma_lower"] == "1" and intervals[40]["sigma_upper"] == "2"
    assert intervals[72]["sigma_upper"] == "1"
    assert intervals[24].get("strictly_optimal_never") is True

    price_rows = {r["storage_price_sigma"]: r for r in long_cycle["optimal_capacity_by_storage_price"]}
    assert price_rows["5/2"]["optimal_capacities"] == [16]
    assert price_rows["3/2"]["optimal_capacities"] == [40]
    assert price_rows["1/2"]["optimal_capacities"] == [72]
    assert price_rows["4"]["optimal_capacities"] == [0]
    assert price_rows["3"]["optimal_capacities"] == [0, 16]

    # Partial cache strictly beats both no-cache and full-cache at sigma=5/2.
    seq = long_cycle["sequence"]
    front = lib.cache_capacity_frontier(seq, types, compile_weight=1)
    rows = {r["capacity_bits"]: r for r in front["rows"]}
    sigma = Fraction(5, 2)
    total_partial = sigma * 16 + rows[16]["compile_gates"]
    total_none = rows[0]["compile_gates"]
    total_full = sigma * 72 + rows[72]["compile_gates"]
    assert total_partial < total_none
    assert total_partial < total_full
    assert total_partial == 192

    # Short cycle: capacity 40 dominates the full 72-bit cache at every
    # positive storage price and is strictly optimal for 0 < sigma < 1.
    short = [w for w in dc["witness_sequences"] if w["name"] == "short_cycle"][0]
    short_intervals = {
        r["capacity_bits"]: r for r in short["frontier"]["storage_price_intervals"]
    }
    assert short_intervals[40]["sigma_upper"] == "1"
    assert short_intervals[40]["sigma_lower"] is None
    short_price = {
        r["storage_price_sigma"]: r for r in short["optimal_capacity_by_storage_price"]
    }
    assert short_price["1/2"]["optimal_capacities"] == [40]


def test_belady_counterexamples_exact(catalog, results):
    dc = results["dynamic_cache"]
    by_id = {t["id"]: t for t in catalog}
    types = [by_id["W2_A"], by_id["W3_A"], by_id["W4_A"]]

    # CA-linked bypass counterexample: [W2, W3, W2], capacity 24 bits.
    w_bp = dc["belady_counterexamples"]["ca_bypass_allowed"]
    assert w_bp["sequence"] == [0, 1, 0]
    assert w_bp["capacity_bits"] == 24
    assert w_bp["belady"]["compile_gates"] == 56
    assert w_bp["belady"]["misses"] == 3
    assert w_bp["offline_dp"]["compile_gates"] == 40
    assert w_bp["offline_dp"]["misses"] == 2
    bel = lib.cache_belady([0, 1, 0], types, 24)
    dp = lib.cache_dp([0, 1, 0], types, 24)
    assert bel["compile_gates"] == 56 and dp["compile_gates"] == 40

    # CA-linked eviction-choice counterexample with mandatory insertion:
    # [W2, W3, W4, W2, W3], capacity 56 bits.
    w_ev = dc["belady_counterexamples"]["ca_mandatory_insert"]
    assert w_ev["sequence"] == [0, 1, 2, 0, 1]
    assert w_ev["capacity_bits"] == 56
    assert w_ev["belady"]["compile_gates"] == 96
    assert w_ev["belady"]["misses"] == 4
    assert w_ev["offline_dp"]["compile_gates"] == 88
    assert w_ev["offline_dp"]["misses"] == 4
    mand = lib.cache_mandatory_insert_dp([0, 1, 2, 0, 1], types, 56)
    exact = lib.cache_dp([0, 1, 2, 0, 1], types, 56)
    assert mand["compile_gates"] == 88
    assert exact["compile_gates"] == 72 and exact["misses"] == 3

    # Abstract weighted cache (equal 16-bit programs, compile costs 1/50/2).
    ab = dc["belady_counterexamples"]["abstract_weighted_bypass_allowed"]
    assert ab["sequence"] == [0, 1, 0]
    assert ab["belady"]["compile_gates"] == 52
    assert ab["offline_dp"]["compile_gates"] == 51
    am = dc["belady_counterexamples"]["abstract_weighted_mandatory_insert"]
    assert am["sequence"] == [0, 1, 2, 0, 1]
    assert am["belady"]["compile_gates"] == 103
    assert am["offline_dp"]["compile_gates"] == 54
    assert am["belady"]["misses"] == am["offline_dp"]["misses"] == 4


def test_seeded_cache_panel_consistency(results):
    panel = results["dynamic_cache"]["seeded_sequence_panel"]
    assert panel["checks"] == 420
    assert panel["exact_worse_than_policies"] == 0
    assert panel["exact_better_than_belady"] == 185
    assert panel["exact_better_than_lru"] == 202
    assert panel["exact_better_than_fifo"] == 198
    assert panel["exact_better_than_mandatory"] == 184
    assert panel["full_capacity_checks"] == 60
    assert panel["full_capacity_policy_agreement"] == 60
    assert panel["total_misses_exact"] + panel["total_hits_exact"] == 60 * 8 * 7


# ---------------------------------------------------------------------------
# Multi-host placement
# ---------------------------------------------------------------------------


def test_placement_witnesses_exact(catalog, results):
    by_id = {t["id"]: t for t in catalog}
    types = [by_id["W2_A"], by_id["W3_A"], by_id["W4_A"]]
    rows = {
        w["name"]: w["analysis"]
        for w in results["multi_host_placement"]["witnesses"]
    }
    a = rows["capacity_binding_partial_beats_all"]
    assert a["best"]["masks"] == [[0, 1], [0, 2]]
    assert a["best"]["host_program_storage_bits"] == [40, 48]
    assert a["best"]["scalar_cost"] == 1192
    assert a["all_local_tables"]["scalar_cost"] == 3608
    assert a["full_replicated"]["feasible"] is False
    assert a["host_independent_optimum"]["scalar_cost"] == 1208
    assert a["partial_beats_all_or_none"] is True
    assert a["partial_beats_host_independent_scalar"] is True
    # Hand-recomputation of the winning configuration vector:
    # state=50, program_storage=88, table_storage=256+192=448,
    # compile_program=16+24+32=72, compile_table=256+192=448,
    # runtime lookups=2+4=6, runtime program gates=48+32=80.
    assert a["best"]["state_bits"] == 50
    assert a["best"]["program_storage_bits"] == 88
    assert a["best"]["table_storage_bits"] == 448
    assert a["best"]["total_storage_bits"] == 586
    assert a["best"]["compile_program_gates"] == 72
    assert a["best"]["compile_table_gates"] == 448
    assert a["best"]["compile_gates"] == 520
    assert a["best"]["runtime_table_lookups"] == 6
    assert a["best"]["runtime_program_gate_evals"] == 80
    assert a["best"]["runtime_ops_total"] == 86
    assert a["best"]["scalar_cost"] == 586 + 520 + 86

    b = rows["full_feasible_partial_beats_full_runtime_high"]
    assert b["full_replicated"]["feasible"] is True
    assert b["best"]["masks"] == [[2], [2]]
    assert b["best"]["scalar_cost"] == 6963
    assert b["full_replicated"]["scalar_cost"] == 8427
    assert b["all_local_tables"]["scalar_cost"] == 7027
    assert b["partial_beats_all_or_none"] is True

    # Independent exhaustive check of the placement witness A best scalar.
    host_counts = [[9, 2, 1], [2, 2, 3]]
    caps = [40, 48]
    best = None
    best_masks = []
    for m0 in range(8):
        m0_idx = [i for i in range(3) if (m0 >> i) & 1]
        if sum(types[i]["program_storage_bits"] for i in m0_idx) > caps[0]:
            continue
        for m1 in range(8):
            m1_idx = [i for i in range(3) if (m1 >> i) & 1]
            if sum(types[i]["program_storage_bits"] for i in m1_idx) > caps[1]:
                continue
            cost = lib.placement_cost_for_masks(
                types, host_counts, [m0_idx, m1_idx], 2, lib.weights(1, 1), caps
            )
            if best is None or cost["scalar_cost"] < best:
                best = cost["scalar_cost"]
                best_masks = [[m0_idx, m1_idx]]
            elif cost["scalar_cost"] == best:
                best_masks.append([m0_idx, m1_idx])
    assert best == 1192
    assert sorted(best_masks) == [[[0, 1], [0, 2]]]


def test_seeded_placement_panel_consistency(results):
    panel = results["multi_host_placement"]["seeded_placement_panel"]
    assert panel["cases"] == 40
    for preset, stats in panel["aggregate_by_preset"].items():
        assert stats["cases"] == 40
        assert stats["full_replicated_feasible"] + stats["full_replicated_infeasible"] == 40
        assert stats["partial_beats_all_or_none"] <= stats["partial_placement_optimum"]
        assert stats["partial_beats_all_or_none"] <= stats["partial_beats_all_local"]
        assert stats["feasible_configs_total"] > 0
    assert results["multi_host_placement"]["feasible_configs_checked"] > 0


# ---------------------------------------------------------------------------
# Ledger / notes presence
# ---------------------------------------------------------------------------


def test_claims_and_notes_present():
    assert CLAIMS_PATH.exists()
    assert NOTES_PATH.exists()
    lines = CLAIMS_PATH.read_text().strip().splitlines()
    assert lines[0].startswith("id\tclaim\tstatus")
    rows = [line.split("\t") for line in lines[1:] if line.strip()]
    assert len(rows) >= 6
    ids = {r[0] for r in rows}
    assert "L7R5B-01" in ids
    statuses = {r[2] for r in rows}
    assert statuses <= {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    notes = NOTES_PATH.read_text()
    assert "threshold" in notes.lower()
    assert "partial" in notes.lower()
    assert "Belady" in notes
