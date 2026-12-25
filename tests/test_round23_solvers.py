from __future__ import annotations
from fractions import Fraction
from experiments.round23_solvers import core, sections

def test_differential_and_negative():
    d = sections.check_differential()["row"]
    assert d["ok"] and d["count"] == 12
    assert all(c["ok"] and c["verified"] for c in d["cases"])
    n = sections.check_negative()["row"]
    assert n["ok"] and n["count"] >= 100
    assert any(c["negative_witness"] for c in n["cases"] if not c["feasible"])
    assert all(c["witness_ok"] for c in n["cases"])
    for c in n["cases"]:
        if not c["feasible"]:
            w = c["negative_witness"]
            assert w is not None and w["side_equal"] and w["target_differs"] and w["decoder_views_equal"]
    fd = sections.check_finite_operational_differential()["row"]
    assert fd["ok"] and fd["count"] >= 9 and all(c["ok"] for c in fd["cases"])
    assert sections.check_polymatroid_matroid()["passed"]

def test_metamorphic_and_catalogue():
    assert sections.check_metamorphic()["passed"]
    cat = sections.check_catalogue()["row"]
    assert cat["ok"] and len(cat["rows"]) == 10
    ids = {r["id"] for r in cat["rows"]}
    assert ids == {f"CAT-{i:02d}" for i in range(1, 11)}
    cat7 = next(r for r in cat["rows"] if r["id"] == "CAT-07")
    assert cat7["strongest_failed"].startswith("every Shannon")
    assert "open" in cat7["operational"]
    cat5 = next(r for r in cat["rows"] if r["id"] == "CAT-05")
    assert "NOT a valid lower bound" in cat5["tier0_cut"]
    assert all(r["mechanically_checked"] for r in cat["rows"])
    assert cat["evidence_summary"] and all(cat["evidence_summary"].values())
    assert {"c5", "triangle", "xor", "cycle3", "disjoint", "zy", "v8", "separation", "locality"} <= set(cat["evidence_summary"])
