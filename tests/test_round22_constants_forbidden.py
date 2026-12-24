"""Tests for Round-22 constants-forbidden exact lane."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round22_constants_forbidden import core, sections


def test_results_summary_and_manifest():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 12
    assert res["summary"]["checks_passed"] == 12
    assert res["summary"]["failed_checks"] == []
    manifest = json.loads(Path("experiments/round22_constants_forbidden/manifest.json").read_text())
    assert manifest["check_count"] == 12
    assert manifest["claim_count"] == 10


def test_threshold_and_atlas_at_required_t():
    for g in core.all_atlas(4):
        n, edges = g["n"], g["edges"]
        tau, x2, th = core.choose_best_cover(n, edges, [1] * n)
        for t in (th["required_t"], th["required_t"] + 1):
            r = core.construct_forbidden(n, edges, [1] * n, x2, t)
            assert r["ok"], (n, edges, th, t)


def test_exact_t1_k4_gap():
    edges = [(u, v) for u in range(4) for v in range(u + 1, 4)]
    row = core.exact_base_forbidden(4, edges, allow_constants=False)
    assert row["min_product"] == 32
    assert row["lower_product_constants_forbidden"] == 16
    assert row["gap_bits_if_power_two"] == 1


def test_star_and_prime_power():
    for k in (1, 2, 3):
        for t in (1, 2):
            r = core.exact_star_p2_forbidden_certificate(k, t)
            assert r["all_ok"]
            assert r["product"] == 1 << (2 * t + k - 1)
    p = core.prime_power_star_counterexample(3, 1)
    assert p["min_integer_product"] == 20
    assert p["naive_formula_product"] == 18
    assert p["naive_refuted"]


def test_mandatory_dimension_k4():
    r = core.k4_mandatory_dimension_certificate()
    assert r["rows"][0]["lp_optimal"] == "4"
    assert not r["rows"][0]["linear_subspace_attainable"]
    assert r["rows"][1]["lp_optimal"] == "8"
    assert r["rows"][1]["linear_subspace_attainable"]
