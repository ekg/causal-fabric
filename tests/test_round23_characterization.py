"""Tests for Round-23 characterization lane."""
from __future__ import annotations
from experiments.round23_characterization import core, sections


def test_coverage_enumeration_and_theorem():
    r = sections.check_coverage_theorem_small()
    assert r["passed"]
    e = r["enumeration"]
    assert e["instances_checked"] > 100
    assert e["coverage_true"] > 0 and e["coverage_false"] > 0
    assert e["failures"] == []


def test_single_demand_disjoint_and_xor():
    r = sections.check_single_demand_disjoint_exact()
    assert r["passed"] and r["split_case"]["t_cost"] == 10
    x = sections.check_xor_separation()
    assert x["passed"], x
    assert x["row"]["t2_distributed_cost"] == 4
    assert x["row"]["t2_common_cost"] == 2
    assert not x["row"]["t2_bad_map_feasible"]


def test_common_source_cycle3_collapse():
    r = sections.check_common_source_cycle3()
    assert r["passed"], r
    assert r["row"]["t2_cost"] == 3
    assert r["row"]["t3_cost"] == 5
    assert r["row"]["fractional_cover_opt"] == "3/2"
    assert r["row"]["integral_cut_opt"] == 2
