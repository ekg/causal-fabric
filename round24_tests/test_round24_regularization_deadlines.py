"""Tests for Round-24 regularization-with-deadlines lane."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_regularization_deadlines import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round24_regularization_deadlines"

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

def test_c5_and_burst_profiles():
    res = json.loads((LANE / "data" / "results.json").read_text())
    c5 = res["checks"]["c5_deadline_collapse"]
    assert c5["ok"] and c5["C_infty"] == "5/2" and c5["Delta_D"]["0"] == "1/2"
    b = res["checks"]["burst_polynomial_overhead"]
    assert b["ok"] and len(b["rows"]) == 12
    sep = res["checks"]["same_asymptotics_different_regularization_time"]
    assert sep["ok"] and sep["T_epsilon_F_1_1"] == 9 and sep["T_epsilon_F_1_10"] == 99

def test_state_limited_gap():
    res = json.loads((LANE / "data" / "results.json").read_text())
    st = res["checks"]["state_limited_persistent_gap"]
    assert st["ok"] and st["rows_total"] == 3*4*4*5
    assert st["persistent_gap_witness"]["C_causal"] == "2"
