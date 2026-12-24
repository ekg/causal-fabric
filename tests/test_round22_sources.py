"""Tests for Round-22 sources."""
from __future__ import annotations
import json
from pathlib import Path
from experiments.round22_sources import sections

def test_sources():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 5 and res["summary"]["checks_passed"] == 5
    man = json.loads(Path("experiments/round22_sources/manifest.json").read_text())
    assert man["check_count"] == 5 and man["claim_count"] == 8
