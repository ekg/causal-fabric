"""Lean contract tests for Round 2 Program C1 (no audit loop)."""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import evaluator as ev  # noqa: E402
import generator as gen  # noqa: E402


def test_h360_count_g36_subset_and_equivariance():
    rules = gen.all_rules()
    assert len(rules) == 360
    assert sum(r["is_g36"] for r in rules) == 36
    for r in rules:
        v = gen.validate_kernel_syntax(r["kernel"])
        assert v["row_sum_violations"] == 0
        assert v["swap_equivariance_violations"] == 0
    assert sum(ev.complement_symmetric(r["kernel"]) for r in ev.h360_catalog()) == 24


def test_complete_spatial_order_zero_and_control_profiles():
    # identity: complete K4 has 3 symmetry orbits and 3 frozen sink classes.
    K_id = ev.h360_kernel(0, 0, 2)
    p_id = ev.profile_world(4, "complete", K_id)
    assert p_id["orbit_count"] == 3
    assert p_id["sink_scc_count"] == 3
    assert p_id["inits"]["iid_uniform"]["frozen_only"] is True
    assert p_id["inits"]["iid_uniform"]["uniform_stationary"] is True
    assert p_id["inits"]["iid_uniform"]["expected_spatial_order"] == "0/1"
    assert p_id["inits"]["all0"]["expected_disagreement"] == "0/1"

    # matched random-reset noise: unique active class, uniform stationary,
    # expected spatial order 0 and disagreement 1/2.
    K_reset = ev.control_kernels()["random_reset"]
    p_reset = ev.profile_world(4, "complete", K_reset)
    assert p_reset["sink_scc_count"] == 1
    for init in ("iid_uniform", "all0"):
        pr = p_reset["inits"][init]
        assert pr["uniform_stationary"] is True
        assert pr["absorbed_by_type"]["active_heterogeneous"] == "1/1"
        assert pr["expected_spatial_order"] == "0/1"
        assert pr["expected_disagreement"] == "1/2"

    # split anti-alignment: complete spatial order 0; even cycle frozen
    # heterogeneous spatial order (n-2)/(2(n-1)); odd cycle active positive.
    K_split = ev.h360_kernel(2, 2, 2)
    assert ev.profile_world(6, "complete", K_split)["inits"]["iid_uniform"][
        "expected_spatial_order"
    ] == "0/1"
    cyc6 = ev.profile_world(6, "cycle", K_split)["inits"]["iid_uniform"]
    assert cyc6["expected_spatial_order"] == "2/5"
    assert cyc6["absorbed_by_type"]["frozen_heterogeneous"] == "1/1"
    cyc5 = ev.profile_world(5, "cycle", K_split)["inits"]["iid_uniform"]
    assert cyc5["expected_spatial_order"] == "1/5"
    assert cyc5["absorbed_by_type"]["active_heterogeneous"] == "1/1"


def test_observer_source_public_only():
    text = (ROOT / "observer.py").read_text().lower()
    for forbidden in ("hidden", "private", "generator", "evaluator", "null_models"):
        assert forbidden not in text


def test_committed_run_exact_and_controls():
    manifest = json.loads((ROOT / "data" / "run_manifest.json").read_text())
    report = json.loads(
        (ROOT / "data" / "evaluation" / "evaluation_report.json").read_text()
    )
    assert manifest["deterministic_regeneration_match"] is True
    assert manifest["observer_source_audit"]["public_only_source"] is True
    assert report["score"]["world_count"] == 576
    assert report["score"]["world_exact_match_count"] == 576
    assert report["score"]["field_matches"] == report["score"]["field_total"]
    assert report["score"]["mismatch_count"] == 0
    assert all(c["all_pre_registered_checks_pass"] for c in report["control_checks"])
