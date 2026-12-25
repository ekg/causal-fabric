"""Tests for Round-24 spatial/causal geometry lane."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_spatial_geometry import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round24_spatial_geometry"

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

def test_layout_path_and_additivity():
    res = json.loads((LANE / "data" / "results.json").read_text())
    lay = res["checks"]["layout_conflict_gap2"]
    assert lay["ok"] and lay["conflict_gap"] == 2 and lay["permutations"] == 24
    path = res["checks"]["path_propagation_and_joint_counterexample"]
    assert path["ok"] and path["counterexample"]["joint_schedule_exists_by_T"] is False
    assert path["counterexample"]["causal_cone_single_token_ok"] and path["counterexample"]["aggregate_edge_slots_ok"]
    add = res["checks"]["dedicated_relay_additivity"]
    assert add["ok"] and len(add["rows"]) == 12

def test_metric_and_rule150():
    res = json.loads((LANE / "data" / "results.json").read_text())
    metric = res["checks"]["intrinsic_causal_metric"]
    assert metric["ok"] and len(metric["rows"]) == 3
    r150 = res["checks"]["rule150_ring_and_causal_cone"]
    assert r150["ok"] and r150["spacetime"]["cone_ok"]
    rows = {r["n"]: r for r in r150["rows"]}
    assert rows[6]["invertible"] is False and rows[4]["invertible"] is True
