"""Tests for Round-22 CA/locality audit."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round22_ca_locality_audit import core, sections


def test_audit():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 3 and res["summary"]["all_checks_passed"] is True
    man = json.loads(Path("experiments/round22_ca_locality_audit/manifest.json").read_text())
    assert man["check_count"] == 3 and man["claim_count"] == 3
    assert core.layout_conflict()["ok"] and core.rule150()["ok"] and core.k4()["ok"]
