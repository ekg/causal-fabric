"""Tests for Round-22 hypergraph collapse lane."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round22_hypergraph import core, sections


def test_summary_manifest_and_lp():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 8
    assert res["summary"]["checks_passed"] == 8
    assert res["summary"]["failed_checks"] == []
    man = json.loads(Path("experiments/round22_hypergraph/manifest.json").read_text())
    assert man["check_count"] == 8 and man["claim_count"] == 9
    tau, x, D, a = core.choose_cover_lp(4, [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)], [1, 1, 1, 1])
    assert str(tau) == "4/3" and D == 3 and a == [1, 1, 1, 1]


def test_mds_and_bytes():
    r = core.mds_construction(3, [(0, 1), (1, 2), (0, 2)], [1, 1, 1], 1, True)
    assert r["ok"] and r["R"] == 2 and r["M"] == 3 and r["rank_bad_count"] == 0
    assert r["cost_ok"] and r["edge_share_ok"]


def test_exact_partition_rounding():
    tri = core.exact_partition_hypergraph(3, [(0, 1), (1, 2), (0, 2)], 1)
    assert tri["min_ceil_bits"] == 2 and tri["min_product"] == 4
    tri2 = core.exact_partition_hypergraph(3, [(0, 1), (1, 2), (0, 2)], 2)
    assert tri2["min_ceil_bits"] == 3 and tri2["min_product"] == 8
