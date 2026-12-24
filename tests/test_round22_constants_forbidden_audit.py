"""Tests for Round-22 constants-forbidden independent audit."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round22_constants_forbidden_audit import core, sections


def test_audit_summary_and_manifest():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 6
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    man = json.loads(Path("experiments/round22_constants_forbidden_audit/manifest.json").read_text())
    assert man["check_count"] == 6
    assert man["claim_count"] == 5


def test_independent_k4_and_prime_power():
    k1, k2, ok = core.k4_lines()
    assert k1 == 3 and k2 == 5 and ok
    (val, m), upper, naive = core.star_odd(3, 1)
    assert val == 20 and m == 2 and upper == 20 and naive == 18
