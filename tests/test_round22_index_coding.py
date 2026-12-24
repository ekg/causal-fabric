"""Tests for Round-22 persistent incompatibility/C5 calibration."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round22_index_coding import core, sections


def test_summary_manifest_and_operational_defs():
    res = sections.build_results()
    assert res["summary"]["check_count"] == 7
    assert res["summary"]["checks_passed"] == 7
    assert res["summary"]["failed_checks"] == []
    man = json.loads(Path("experiments/round22_index_coding/manifest.json").read_text())
    assert man["check_count"] == 7 and man["claim_count"] == 8


def test_codes_and_mais():
    assert core.check_scalar_binary_code()["ok"]
    v = core.check_vector_code()
    assert v["ok"] and v["broadcast_bits"] == 5 and v["broadcast_rank"] == 5
    m = core.compute_mais_c5()
    assert m["mais"] == 2 and len(m["independent_max_sets"]) == 5


def test_entropy_certificate_and_bounds():
    e = core.check_entropy_lower_bound_certificate()
    assert e["ok"]
    assert e["combined_expression"] == {str(("h", 32)): "2", str(("t", 0)): "-5"}
    rows = core.block_rate_bounds(4)
    assert rows[1]["lower_bits"] == "5" and rows[1]["upper_bits"] == "5"
    assert all(r["lower_le_upper"] for r in rows)
