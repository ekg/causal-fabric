"""Tests for Round-22 hypergraph independent audit."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round22_hypergraph_audit import core, sections


def test_audit_summary_and_manifest():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 6
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    man = json.loads(Path("experiments/round22_hypergraph_audit/manifest.json").read_text())
    assert man["check_count"] == 6 and man["claim_count"] == 5


def test_independent_mds_and_partition():
    r = core.mds_recheck(3, [(0, 1), (1, 2), (0, 2)], [1, 1, 1], 1)
    assert r["R"] == 2 and r["M"] == 3 and r["bad_subsets"] == 0 and r["edge_ok"]
    assert r["cost"] == r["expected"]
    p = core.exact_partitions(3, [(0, 1), (1, 2), (0, 2)], 1)
    assert p["product"] == 4 and p["ceil"] == 2
