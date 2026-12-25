from __future__ import annotations
from fractions import Fraction
from experiments.round23_solvers import core, sections

def test_differential_and_negative():
    d = sections.check_differential()["row"]
    assert d["ok"] and d["count"] == 12
    assert all(c["ok"] and c["verified"] for c in d["cases"])
    n = sections.check_negative()["row"]
    assert n["ok"] and n["count"] == 6
    assert any(c["negative_witness"] for c in n["cases"] if not c["feasible"])

def test_metamorphic_and_catalogue():
    assert sections.check_metamorphic()["passed"]
    cat = sections.check_catalogue()["row"]
    assert cat["ok"] and len(cat["rows"]) == 10
    ids = {r["id"] for r in cat["rows"]}
    assert ids == {f"CAT-{i:02d}" for i in range(1, 11)}
    assert next(r for r in cat["rows"] if r["id"] == "CAT-07")["strongest_failed"].startswith("every Shannon")
