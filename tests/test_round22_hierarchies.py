"""Tests for Round-22 hierarchies lane."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round22_hierarchies import core, sections


def test_summary_manifest():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 6
    assert res["summary"]["checks_passed"] == 6
    assert res["summary"]["failed_checks"] == []
    man = json.loads(Path("experiments/round22_hierarchies/manifest.json").read_text())
    assert man["check_count"] == 6 and man["claim_count"] == 7


def test_local_hierarchy_and_tree():
    r = core.check_tree_and_cycle_consistency()
    assert r["ok"] and r["path_rule_pairs_checked"] == 256
    lv = core.local_marginal_levels()
    assert lv["ok"] and lv["K3_level3_global_solutions"] == 0


def test_algebra_and_kernels():
    assert core.check_minplus_algebra()["ok"]
    assert core.check_pareto()["ok"]
    r = core.check_regularized_kernels()
    assert r["ok"] and r["lambda_A"] == "0" and r["lambda_B"] == "0"
