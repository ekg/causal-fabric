"""Tests for Round-22 hierarchies audit."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round22_hierarchies_audit import core, sections


def test_audit():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 4 and res["summary"]["all_checks_passed"] is True
    man = json.loads(Path("experiments/round22_hierarchies_audit/manifest.json").read_text())
    assert man["check_count"] == 4 and man["claim_count"] == 4
    assert core.ac_path_all()["ok"]
    assert core.cycle_not_equal(3)["ok"] and core.cycle_not_equal(5)["ok"]
    assert core.minplus_kernels()["ok"]
