"""Tests for Round-22 campaigns lane."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round22_campaigns import core, sections


def test_summary_manifest():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 6
    assert res["summary"]["checks_passed"] == 6
    assert res["summary"]["failed_checks"] == []
    man = json.loads(Path("experiments/round22_campaigns/manifest.json").read_text())
    assert man["check_count"] == 6 and man["claim_count"] == 7


def test_xor_and_triangles():
    r1 = core.xor_partition_exhaustive(1)
    r2 = core.xor_partition_exhaustive(2)
    assert r1["distributed_min_product"] == 4 and r1["common_source_min_product"] == 2
    assert r2["distributed_min_product"] == 16 and r2["common_source_min_product"] == 4
    t = core.triangle_codes()
    assert t["undirected"]["ok"] and t["directed"]["ok"]
    assert t["undirected"]["bits"] == 1 and t["directed"]["bits"] == 2
    assert core.directed_triangle_entropy_certificate()["ok"]


def test_obstructions():
    v = core.check_vamos_matroid()
    assert v["ok"] and v["ingleton_defect"] == -1 and v["ingleton_lhs"] == 15 and v["ingleton_rhs"] == 16
    z = core.check_zhang_yeung_polymatroid()
    assert z["ok"] and z["zy_expression_left_minus_rhs"] == "-1"
    assert z["mutual_informations"]["I(C;D)"] == "1"
