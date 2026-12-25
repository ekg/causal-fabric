"""Tests for Round-24 graph compatibility lane."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_graphs import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round24_graphs"

def test_results_manifest_checks():
    res = json.loads((LANE / "data" / "results.json").read_text())
    man = json.loads((LANE / "manifest.json").read_text())
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == 7
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == man["results_sha256"]
    assert len(data) == man["results_bytes"]
    for rel, want in man["source_sha256"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == want

def test_d0_q2_and_q3():
    res = json.loads((LANE / "data" / "results.json").read_text())
    d0 = res["checks"]["d0_exhaustive_q2_3colourability"]
    assert d0["ok"] and d0["checked_graphs"] == 1099 and d0["mismatches"] == []
    assert d0["orthogonality_graph"] == [[1, 2], [0, 2], [0, 1]]
    a3 = res["checks"]["d0_affine_q3_partial"]
    assert a3["ok"] and a3["partition_count"] == 4
    assert all(a3["orthogonality_matrix"][i][j] for i in range(4) for j in range(4) if i != j)

def test_kg62_and_weighted_bound():
    res = json.loads((LANE / "data" / "results.json").read_text())
    kg = res["checks"]["kg62_fractional_vs_chromatic_separation"]
    assert kg["ok"] and kg["n"] == 15 and kg["alpha"] == 5
    assert kg["fractional_chromatic_exact"] == "3"
    assert kg["3_colorable"] is False and kg["4_colorable"] is True
    assert kg["weighted_bound_q2_D0"] is True
    named = res["checks"]["named_graph_checks"]
    assert named["ok"] and named["C5"]["chi_f"] == "5/2"
    wr = res["checks"]["weighted_fractional_chromatic_bound_algebra"]
    assert wr["ok"] and len(wr["rows"]) == 12


def test_grotzsch_and_w5_fractional_separations():
    res=json.loads((LANE/"data"/"results.json").read_text())
    g=res["checks"]["grotzsch_and_w5_separations"]
    assert g["ok"]
    assert g["grotzsch_11_vertex"]["chi_f"]=="29/10" and g["grotzsch_11_vertex"]["chi"]==4
    assert g["odd_wheel_w5"]["chi_f"]=="7/2" and g["odd_wheel_w5"]["chi"]==4
