"""Tests for independent Round-21 regularization audit."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

from experiments.round21_regularization_audit import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round21_regularization_audit"
RESULTS = LANE / "data" / "results.json"
MANIFEST = LANE / "manifest.json"


def _load():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def test_manifest_schema_and_determinism():
    r = _load(); m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert r["lane"] == "round21_regularization_audit"
    assert r["owner"] == "round21-regularization-audit"
    assert r["round"] == 21
    assert r["summary"]["all_checks_passed"] is True
    assert r["summary"]["check_count"] == 4
    assert m["results_sha256"] == hashlib.sha256(RESULTS.read_bytes()).hexdigest()
    assert m["results_bytes"] == RESULTS.stat().st_size
    assert m["claim_count"] == 3
    for rel, want in m["source_sha256"].items():
        p = ROOT / rel
        assert p.exists() and hashlib.sha256(p.read_bytes()).hexdigest() == want
    before = RESULTS.read_bytes()
    proc = subprocess.run([sys.executable, "-m", "experiments.round21_regularization_audit.run_all"],
                          cwd=str(ROOT), capture_output=True, text=True, check=True)
    assert "results_sha256" in proc.stdout
    assert RESULTS.read_bytes() == before


def test_independent_checks():
    c = {x["name"]: x for x in _load()["checks"]}
    assert c["target_integrity_schema_claims"]["passed"]
    assert c["independent_bipartite_and_one_shot_gap"]["passed"]
    assert c["independent_bipartite_and_one_shot_gap"]["positive_gap_rows"][0]["n"] == 4
    assert c["independent_clique_product_form_star"]["passed"]
    assert c["audit_verdict_and_claim_statuses"]["passed"]
    assert len(core.P4) == 15
    assert core.md(core.P4[0], core.P4[0], 4) is False
