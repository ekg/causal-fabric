"""Tests for Round-22 CA/locality lane."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round22_ca_locality import core, sections


def test_summary_manifest():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 5
    assert res["summary"]["checks_passed"] == 5
    assert res["summary"]["failed_checks"] == []
    man = json.loads(Path("experiments/round22_ca_locality/manifest.json").read_text())
    assert man["check_count"] == 5 and man["claim_count"] == 6


def test_layout_and_costs():
    lc = core.layout_conflict_certificate()
    assert lc["ok"] and lc["conflict_gap"] == 2 and lc["min_combined_one_shared_layout"] == 8
    assert core.lightcone_and_cost_vectors()["ok"]
    assert core.swap_cut_bound()["ok"]
    assert core.k4_batching_resolution()["ok"]
