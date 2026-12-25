"""Tests for Round-24 memory/rigidity lane."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_memory_rigidity import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round24_memory_rigidity"

def test_results_manifest_and_checks():
    res = json.loads((LANE / "data" / "results.json").read_text())
    man = json.loads((LANE / "manifest.json").read_text())
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == 7
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == man["results_sha256"]
    assert len(data) == man["results_bytes"]
    for rel, want in man["source_sha256"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == want

def test_bounds_residuals_and_simulation():
    res = json.loads((LANE / "data" / "results.json").read_text())
    mb = res["checks"]["memory_formula_bounds"]
    assert mb["ok"] and len(mb["rows"]) == 5
    enc = res["checks"]["encoder_residual_lower_q2"]
    assert enc["ok"] and [r["lower_state_bound"] for r in enc["rows"]] == [1, 2, 4, 8]
    dec = res["checks"]["decoder_residual_lower_q2"]
    assert dec["ok"] and [r["lower_state_bound"] for r in dec["rows"]] == [1, 2, 4, 8]
    sim = res["checks"]["decoder_window_exact_simulation"]
    assert sim["ok"] and len(sim["rows"]) == 5

def test_memoryless_collapse_and_rigidity():
    res = json.loads((LANE / "data" / "results.json").read_text())
    ml = res["checks"]["memoryless_D1_collapse"]
    assert ml["ok"] and ml["max_pairwise_orthogonal"] == 3 and ml["balanced_functions"] == 6
    rig = res["checks"]["d0_q2_rigidity"]
    assert rig["ok"] and rig["K3_count"] == 6 and rig["K2_ordered_valid_pairs"] == 6
