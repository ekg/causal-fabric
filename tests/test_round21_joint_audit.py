"""Tests for the independent Round-21 joint-encoding audit lane."""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from experiments.round21_joint_audit import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round21_joint_audit"
RESULTS = LANE / "data" / "results.json"
MANIFEST = LANE / "manifest.json"
CLAIMS = LANE / "claims.tsv"


def _load():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def _checks():
    return {c["name"]: c for c in _load()["checks"]}


def test_manifest_schema_and_claims():
    res = _load()
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert res["lane"] == "round21_joint_audit"
    assert res["owner"] == "round21-joint-audit"
    assert res["round"] == 21
    assert res["prefix"] == "R21JA-"
    assert res["baseline_commit"] == "d5e9a35"
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == len(res["checks"]) == 6
    assert man["results_sha256"] == hashlib.sha256(RESULTS.read_bytes()).hexdigest()
    assert man["results_bytes"] == RESULTS.stat().st_size
    assert man["claim_count"] == 6
    assert man["check_count"] == 6
    for rel, digest in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel
    rows = list(csv.DictReader(CLAIMS.open(encoding="utf-8"), delimiter="\t"))
    assert len(rows) == 6
    for i, r in enumerate(rows, 1):
        assert r["id"] == f"R21JA-{i:02d}"
        assert r["status"] == "proved"
        assert r["owner"] == "round21-joint-audit"
        assert r["round"] == "21"


def test_no_sibling_import_or_floats():
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "math",
                 "statistics", "decimal", "sympy", "networkx", "pandas"}
    for name in ["__init__.py", "core.py", "sections.py", "run_all.py"]:
        tree = ast.parse((LANE / name).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                raise AssertionError(f"float literal in {name}")
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                    mod = ""
                else:
                    mod = node.module or ""
                    names = [mod.split(".")[0]]
                for nm in names:
                    assert nm not in forbidden, (name, nm)
                    if nm == "experiments":
                        assert "round21_joint_audit" in mod
                        assert "round21_joint_encoding" not in mod
                        assert "round20" not in mod and "round19" not in mod


def test_audit_checks_pass():
    c = _checks()
    assert c["target_manifest_claims_and_schema"]["passed"]
    assert c["independent_directions_and_edge_product"]["passed"]
    assert c["independent_base_atlas_cliques_and_gaps"]["passed"]
    assert c["independent_regularized_and_weighted_atlas"]["passed"]
    assert c["analytic_boundaries_and_constants_forbidden"]["passed"]
    assert c["claim_status_and_audit_ledger"]["passed"]
    assert c["independent_directions_and_edge_product"]["target_counts"] == [3, 5, 9, 17]
    assert c["independent_base_atlas_cliques_and_gaps"]["base_rows_count"] == 36
    assert c["independent_base_atlas_cliques_and_gaps"]["k4_gap_bits"] == 1
    assert c["independent_regularized_and_weighted_atlas"]["graph_count"] == 52
    assert c["independent_regularized_and_weighted_atlas"]["weighted_checked"] == 218


def test_determinism_and_independent_recompute():
    before = RESULTS.read_bytes()
    proc = subprocess.run([sys.executable, "-m", "experiments.round21_joint_audit.run_all"],
                          cwd=str(ROOT), capture_output=True, text=True, check=True)
    assert "results_sha256" in proc.stdout
    assert RESULTS.read_bytes() == before
    assert len(core.P4) == 15
    assert core.field_ok(4) is True
    assert core.t_req(5) == 2
    assert core.t_req(6) == 3
