"""Tests for Round-21 graph extension lane."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

from experiments.round21_graph_extension import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round21_graph_extension"
RESULTS = LANE / "data" / "results.json"
MANIFEST = LANE / "manifest.json"


def _load():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def test_schema_manifest_and_checks():
    r = _load(); m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert r["lane"] == "round21_graph_extension"
    assert r["owner"] == "round21-graph-extension"
    assert r["round"] == 21
    assert r["baseline_commit"] == "d5e9a35"
    assert r["summary"]["all_checks_passed"] is True
    assert r["summary"]["failed_checks"] == []
    assert r["summary"]["check_count"] == len(r["checks"]) == 7
    assert m["results_sha256"] == hashlib.sha256(RESULTS.read_bytes()).hexdigest()
    assert m["results_bytes"] == RESULTS.stat().st_size
    assert m["claim_count"] == 7
    for rel, want in m["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    before = RESULTS.read_bytes()
    proc = subprocess.run([sys.executable, "-m", "experiments.round21_graph_extension.run_all"],
                          cwd=str(ROOT), capture_output=True, text=True, check=True)
    assert "results_sha256" in proc.stdout
    assert RESULTS.read_bytes() == before


def test_prime_power_bipartite_ceiling_and_scope():
    c = {x["name"]: x for x in _load()["checks"]}
    assert c["prime_power_projective_directions_and_fields"]["passed"]
    gb = c["generalized_b2_prime_power_joint_encoding"]
    assert gb["passed"] and any(r["p"] == 3 and r["construction_ok"] for r in gb["rows"])
    bp = c["bipartite_all_t_exactness"]
    assert bp["passed"] and bp["bipartite_graph_count"] == 26 and bp["rows_checked"] == 78
    ce = c["ceiling_cost_rounding_scope"]
    assert ce["passed"] and all(r["ceiling_strictly_greater_than_t_log2_3"] for r in ce["p3_rows"])
    assert c["high_girth_and_csp_scope_preserved"]["passed"]
    assert c["open_ledger"]["passed"]
    assert core.gf_is_field(3, 1) and core.gf_is_field(3, 2)
    assert len(core.P4) == 15
