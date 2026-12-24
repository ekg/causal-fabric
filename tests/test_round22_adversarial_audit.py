"""Tests for Round-22 adversarial audit."""
from __future__ import annotations
import json
from pathlib import Path
from experiments.round22_adversarial_audit import sections

def test_audit_summary():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 9
    assert res["summary"]["failed_checks"] == []
    man = json.loads(Path("experiments/round22_adversarial_audit/manifest.json").read_text())
    assert man["check_count"] == 9 and man["claim_count"] >= 5
