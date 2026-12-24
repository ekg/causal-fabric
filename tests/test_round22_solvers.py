"""Tests for Round-22 solvers/catalogue lane."""
from __future__ import annotations
import json
from pathlib import Path
from fractions import Fraction
from experiments.round22_solvers import sections, solver_a as A, solver_b as B

def test_summary():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 5 and res["summary"]["checks_passed"] == 5
    man = json.loads(Path("experiments/round22_solvers/manifest.json").read_text())
    assert man["check_count"] == 5 and man["claim_count"] == 9

def test_differential_basic():
    r = sections.check_lp_differential()
    assert r["passed"] and r["case_count"] >= 25
    pa = A.minimize_cover(3, [(0,1),(1,2),(0,2)], [1,1,1])
    pb = B.maximize_packing(3, [(0,1),(1,2),(0,2)], [1,1,1])
    assert pa["optimal"] == pb["optimal"] == Fraction(3, 2)
