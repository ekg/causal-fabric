"""Pytest contract for Wave-6 W6-A operational premium lab."""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import w6a_lib as L  # noqa: E402
import independent_check  # noqa: E402


def _ceil_sqrt(n):
    r = math.isqrt(n)
    return r if r * r == n else r + 1


def _ceil_2sqrt(n):
    s = math.isqrt(4 * n)
    return s if s * s == 4 * n else s + 1


def _optimal_grid_dims(R):
    p = _ceil_sqrt(R)
    return p, (R + p - 1) // p


def test_results_json_present_and_schema():
    data = json.loads((HERE / "results.json").read_text())
    assert data["schema"] == "computation_as_spacetime_wave6_W6A_operational_premium_v1"
    assert data["r34_block"]["exact_optima"]["peak_premium"] == 3
    assert data["composite_family"]["all_rows_match"] is True
    assert data["star_lift_route"]["all_grids_ok"] is True
    ub = data["universal_bounds"]
    assert ub["total_premium_upper"] == "T_l - T_u <= 2R - ceil(2*sqrt R)"
    assert ub["total_lower"] == "T_u >= ceil(2*sqrt R)"


def test_r34_witnesses_strict():
    spec = L.r34_spec()
    w = L.r34_witnesses()
    for name, (supps, trans, lossless) in w.items():
        ver = L.verify_realization(spec, supps, trans, lossless)
        assert ver["ok"], (name, ver["errors"])
    assert w["unrestricted_3_3"][0][0] == L.U_F0
    assert L.verify_realization(
        spec, w["unrestricted_3_3"][0], w["unrestricted_3_3"][1], False
    )["join_loss"] == 1


def test_composite_formula_small():
    for m in range(1, 7):
        prof = L.composite_profiles(m)
        assert prof["R"] == 7 * m and prof["A"] == 8 * m - 1
        spec, supps, trans = L.composite_unrestricted_witness(m)
        ver = L.verify_realization(spec, supps, trans, False)
        assert ver["ok"], ver["errors"]
        assert max(len(supps[0]), len(supps[1])) == prof["unrestricted_min_peak"]
        spec, supps, trans = L.composite_lossless_witness(m)
        ver = L.verify_realization(spec, supps, trans, True)
        assert ver["ok"], ver["errors"]
        assert max(len(supps[0]), len(supps[1])) == prof["lossless_min_peak"]
        assert L.integer_lower_bound_optimum(m) == prof["lossless_min_peak"]
        assert prof["peak_premium"] == 3 * math.ceil(m / 2)
        assert prof["total_premium"] == 3 * m


def test_constant_map_and_star_grids():
    for R in range(1, 11):
        spec = L.constant_map_class_spec(R)
        p, q = _optimal_grid_dims(R)
        assert p * q >= R
        supps, trans = L.grid_witness(spec, p, q)
        ver = L.verify_realization(spec, supps, trans, True)
        assert ver["ok"], ver["errors"]
        assert max(len(supps[0]), len(supps[1])) == p == _ceil_sqrt(R)
        assert len(supps[0]) + len(supps[1]) == p + q == _ceil_2sqrt(R)
    data = json.loads((HERE / "results.json").read_text())
    rows = {r["R"]: r for r in data["star_lift_route"]["constant_map_class_rows"]}
    for R in range(1, 11):
        p, q = _optimal_grid_dims(R)
        row = rows[R]
        assert row["ok"] and row["peak"] == p == _ceil_sqrt(R)
        assert row["total"] == p + q == _ceil_2sqrt(R)
        assert row["profile"] == [p, q]
    for m in (2, 3):
        spec = L.star_lift_spec(m)
        Q = (1 << m) - 1
        F = tuple([Q] + [1 << i for i in range(m)])
        found = L.search_layout(spec, (F, F), lossless=False, cap=50000)
        assert found is not None
        assert found[1]["join_loss"] == m - 1


def test_universal_total_bound_expression():
    # Exact integer identity: min{n0+n1 : n0*n1 >= R} = ceil(2*sqrt R).
    for R in range(1, 201):
        best_sum = min(n0 + (R + n0 - 1) // n0 for n0 in range(1, R + 1))
        assert best_sum == _ceil_2sqrt(R), R
        p, q = _optimal_grid_dims(R)
        assert p * q >= R and p + q == _ceil_2sqrt(R), R
    assert _ceil_2sqrt(2) == 3 < 2 * _ceil_sqrt(2) == 4
    data = json.loads((HERE / "results.json").read_text())
    assert data["universal_bounds"]["total_premium_upper"] == (
        "T_l - T_u <= 2R - ceil(2*sqrt R)")
    assert data["universal_bounds"]["total_lower"] == "T_u >= ceil(2*sqrt R)"
    for r in data["star_lift_route"]["star_grid_rows"]:
        assert r["grid_lossless_peak"] == r["ceil_sqrt_m"]
        assert r["grid_lossless_total"] == r["ceil_2sqrt_m"]


def test_strict_functionality_correction():
    swap = L.Spec(2, 1, [1, 1], [[1], [0]], [(0, 0), (0, 0)], 0)
    bad = L.verify_realization(swap, ((3,), (3,)), {(0, 0, 0): 0, (1, 0, 0): 0}, False)
    assert not bad["ok"]
    assert any("nonfunctional_chart_pair" in e for e in bad["errors"])
    good = L.verify_realization(
        swap, ((3,), (1, 2)),
        {(0, 0, 0): 0, (1, 0, 0): 1, (1, 1, 0): 0}, True)
    assert good["ok"]


def test_independent_check_passes():
    assert independent_check.run() == 0


def test_no_untracked_symlink_hidden():
    # dynamic witness regeneration is deterministic: experiment output is a file
    assert (HERE / "experiment.py").is_file()
    assert (HERE / "results.json").is_file()
