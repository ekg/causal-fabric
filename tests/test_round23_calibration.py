from __future__ import annotations
from experiments.round23_calibration import core, sections

def test_c5_exact():
    r = sections.check_c5()["row"]
    assert r["ok"]
    assert r["scalar"]["classes"] == 8 and r["scalar"]["states"] == 32
    assert r["vector"]["classes"] == 32 and r["vector"]["states"] == 1024
    assert r["mais"]["mais"] == 2
    assert r["shannon"]["ok"]

def test_xor_triangle_zy_vamos_locality():
    assert sections.check_xor_triangle()["passed"]
    assert sections.check_non_shannon_and_vamos()["passed"]
    loc = sections.check_locality()["row"]
    assert loc["ok"]
    assert loc["layout"]["conflict_gap"] == 2
    assert all(row["equals_2L"] for row in loc["swap_rows"])
