"""Tests for Round-24 higher-order causal recovery lane."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_higher_order import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round24_higher_order"

def test_results_manifest_checks():
    res = json.loads((LANE / "data" / "results.json").read_text())
    man = json.loads((LANE / "manifest.json").read_text())
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == 5
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == man["results_sha256"]
    assert len(data) == man["results_bytes"]
    for rel, want in man["source_sha256"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == want

def test_converse_and_binary_exact_cases():
    res = json.loads((LANE / "data" / "results.json").read_text())
    conv = res["checks"]["higher_order_collision_converse"]
    assert conv["ok"] and len(conv["rows"]) == 24
    b = res["checks"]["binary_D0_MDS_analysis"]
    assert b["ok"]
    assert b["exact_M_2_3_0"] == 4 and b["exact_M_2_4_0"] == 5
    assert b["construction_k3_m4"]["k_subsets_checked"] == 24
    assert b["construction_k4_m5"]["k_subsets_checked"] == 120
    assert b["A_6_3_exact"]["A"] == 8 and b["A_6_3_exact"]["ok"]
    assert b["A_5_3_exact"]["A"] == 4 and b["A_5_3_exact"]["ok"]

def test_f4_bounds_chain_ring_and_smith():
    res = json.loads((LANE / "data" / "results.json").read_text())
    m1 = res["checks"]["k3_binary_D1_memory1_lower_bound"]
    assert m1["ok"] and m1["lower_m"] == 5 and m1["upper_m"] == 9
    assert m1["triples_checked"] == 10 and m1["memory"] == 1
    assert all(r["causal_inverse_mod_z5"] and r["delay_le_1"] for r in m1["rows"])
    ring = res["checks"]["chain_ring_projective_line"]
    assert ring["ok"]
    assert [r["P1_size"] for r in ring["rows"]] == [6, 12, 24]
    sm = res["checks"]["det_vs_invariant_factor_delay"]
    assert sm["ok"]
    assert sm["M2_det_valuation"] == 3 and sm["M2_invariant_factor_valuations"] == [1, 2]
    assert sm["M2_inverse_max_pole_order"] == 2
    assert sm["zI3_det_valuation"] == 3 and sm["zI3_inverse_max_pole_order"] == 1
