"""Tests for Round-24 reconciliation/clock-audit lane."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_reconcile import core, sections, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round24_reconcile"

def test_results_and_manifest():
    res = json.loads((LANE / "data" / "results.json").read_text())
    man = json.loads((LANE / "manifest.json").read_text())
    assert res["lane"] == "round24_reconcile"
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == 3
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == man["results_sha256"]
    assert len(data) == man["results_bytes"]
    for rel, want in man["source_sha256"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == want

def test_cadence_and_preservation_contract():
    res = json.loads((LANE / "data" / "results.json").read_text())
    cad = res["checks"]["cadence_snapshot_hashed"]["row"]
    assert cad["clean"] is True
    assert cad["all_clock_flags_ok"] is True
    assert len(cad["files"]) == len(core.CADENCE_FILES)
    cf = res["checks"]["causal_fabric_r1_23_preserved"]["row"]
    assert cf["base_commit"] == "f92944e"
    assert cf["base_claim_rows"] == 5655
    assert cf["current_starts_with_base_claims_bytes"] is True
    assert cf["round23_counts"]["lanes"] == 8

def test_clock_ledger_has_no_hidden_clock_and_ten_rows():
    ci = sections.core.clock_invariance_ledger()
    assert ci["ok"] and len(ci["rows"]) == 10
    assert any("No primitive global clock" in ci["note"] for _ in [0])
    statuses = {r["status"] for r in ci["rows"]}
    assert "synchronous_indexed_specialization" in statuses
    assert "requires_explicit_source_indexed_emission_assumption" in statuses
    assert "not_part_of_semantics" in statuses
