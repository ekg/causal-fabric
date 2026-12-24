"""Tests for Round-22 index-coding audit lane."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round22_index_coding_audit import core, sections


def test_audit_summary_manifest():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 5
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    man = json.loads(Path("experiments/round22_index_coding_audit/manifest.json").read_text())
    assert man["check_count"] == 5 and man["claim_count"] == 5


def test_independent_codes_entropy():
    assert core.check_scalar()["ok"]
    assert core.check_vector()["ok"]
    assert core.recompute_mais()["mais"] == 2
    assert core.entropy_certificate()["ok"]
