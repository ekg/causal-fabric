"""Tests for Round-24 adversarial audit."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from experiments.round24_adversarial_audit import core, sections
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/"experiments"/"round24_adversarial_audit"
def test_results_and_audit():
    res=json.loads((LANE/"data"/"results.json").read_text()); man=json.loads((LANE/"manifest.json").read_text())
    assert res["summary"]["failed_checks"]==[] and res["summary"]["check_count"]==10
    data=(LANE/"data"/"results.json").read_bytes(); assert hashlib.sha256(data).hexdigest()==man["results_sha256"]
    assert res["checks"]["hygiene_manifests"]["ok"] and res["checks"]["independent_recomputations"]["ok"]
    assert res["checks"]["scope_clock_audit"]["ok"] and res["checks"]["discrepancy_ledger"]["ok"]
    for k in ("source_historical_audit","contract_repro_lab_audit","lean_manuscript_audit","third_audit_consistency","fourth_audit_consistency","fifth_audit_consistency"):
        assert res["checks"][k]["ok"], (k,res["checks"][k])
