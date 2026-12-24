"""Tests for Round-22 campaigns independent audit."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round22_campaigns_audit import core, sections


def test_audit_summary_and_manifest():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 4
    assert res["summary"]["all_checks_passed"] is True
    man = json.loads(Path("experiments/round22_campaigns_audit/manifest.json").read_text())
    assert man["check_count"] == 4 and man["claim_count"] == 4


def test_independent_witnesses():
    assert core.dist_xor(1)["prod"] == 4 and core.dist_xor(2)["prod"] == 16
    t = core.triangle()
    assert t["u_ok"] and t["d_ok"] and t["u_classes"] == 2 and t["d_classes"] == 4
    v = core.vamos()
    assert v["ok"] and v["defect"] == -1
    z = core.zy()
    assert z["ok"] and z["zy"] == "-1"
