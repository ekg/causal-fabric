"""Tests for Round-21 joint-encoding verification lane."""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from experiments.round21_joint_encoding import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round21_joint_encoding"
RESULTS = LANE / "data" / "results.json"
MANIFEST = LANE / "manifest.json"
CLAIMS = LANE / "claims.tsv"


def _load():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def _checks():
    return {c["name"]: c for c in _load()["checks"]}


def test_schema_manifest_and_claim_ledger():
    res = _load()
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert res["lane"] == "round21_joint_encoding"
    assert res["owner"] == "round21-joint-encoding"
    assert res["round"] == 21
    assert res["prefix"] == "R21JE-"
    assert res["baseline_commit"] == "d5e9a35"
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == len(res["checks"]) == 9
    assert man["results_sha256"] == hashlib.sha256(RESULTS.read_bytes()).hexdigest()
    assert man["results_bytes"] == RESULTS.stat().st_size
    assert man["claim_count"] == 11
    assert man["check_count"] == 9
    for rel, digest in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel
    lines = [ln for ln in CLAIMS.read_text(encoding="utf-8").splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    assert len(lines) - 1 == 11
    for i, ln in enumerate(lines[1:], 1):
        cols = ln.split("\t")
        assert len(cols) == len(header)
        assert cols[0] == f"R21JE-{i:02d}"
        assert cols[2] in {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
        assert cols[7] == "round21-joint-encoding"
        assert cols[8] == "21"


def test_hygiene_no_floats_third_party_or_sibling_imports():
    forbidden_mods = {"numpy", "scipy", "random", "time", "datetime", "math",
                      "statistics", "decimal", "sympy", "networkx", "pandas"}
    for name in ["__init__.py", "core.py", "sections.py", "run_all.py"]:
        path = LANE / name
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                pytest.fail(f"float literal in {name}")
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                    mod = ""
                else:
                    mod = node.module or ""
                    names = [mod.split(".")[0]]
                for nm in names:
                    assert nm not in forbidden_mods, (name, nm)
                    if nm == "experiments":
                        assert "round21_joint_encoding" in mod
                        assert "round20" not in mod and "round19" not in mod


def test_projective_directions_and_edge_product():
    chk = _checks()["gf2t_projective_direction_partitions"]
    assert chk["passed"] is True
    assert [r["direction_count"] for r in chk["direction_rows"]] == [3, 5, 9, 17]
    assert all(r["ok"] for r in chk["direction_rows"])
    assert all(r["is_field"] for r in chk["field_rows"])
    low = _checks()["edge_product_and_LP_dual_certificates"]
    assert low["passed"] is True
    assert low["base_product_violations"] == []
    assert all(r["all_vertices_half_integral"] for r in low["polytope_vertex_rows"])


def test_regularized_atlas_and_weighted_theorem():
    reg = _checks()["regularized_theorem_atlas_n_le_5"]
    assert reg["passed"] is True
    assert reg["graph_count"] == 52
    assert reg["threshold_distribution"].get("1", 0) + reg["threshold_distribution"].get("2", 0) == 52
    w = _checks()["weighted_regularized_theorem"]
    assert w["passed"] is True
    assert w["row_count"] == 218
    assert all(r["passed"] for r in w["weight_rows"])
    assert all(r["passed"] for r in w["rational_rows"])
    assert any(r["weights"][-1] == "0" for r in w["rational_rows"])


def test_exact_base_cliques_and_constants_forbidden():
    base = _checks()["exact_t1_base_atlas"]
    assert base["passed"] is True
    assert len(base["rows"]) == 36
    assert any(r["n"] == 4 and r["constants_allowed"] and r["log_gap_bits"] == 1
               for r in base["rows"])
    cl = _checks()["clique_exact_base_and_threshold"]
    assert cl["passed"] is True
    assert [r["min_product"] for r in cl["base_rows"][1:]] == [8, 32, 128, 512, 2048, 8192]
    assert all(r["exact_at_threshold_ok"] for r in cl["threshold_rows"])
    cf = _checks()["constants_forbidden_variants"]
    assert cf["passed"] is True
    assert all(r["formula_2t_plus_k_minus_1"] == r["exact_cost"] for r in cf["star_rows"])


def test_determinism_and_bounds():
    committed = RESULTS.read_bytes()
    proc = subprocess.run([sys.executable, "-m", "experiments.round21_joint_encoding.run_all"],
                          cwd=str(ROOT), capture_output=True, text=True, check=True)
    assert "results_sha256" in proc.stdout
    assert RESULTS.read_bytes() == committed
    # Core exact small recomputation assertions
    assert len(core.PARTITIONS4) == 15
    assert core.required_t_from_chi(3) == 1
    assert core.required_t_from_chi(4) == 2
    assert core.required_t_from_chi(5) == 2
    assert core.required_t_from_chi(6) == 3
    assert core.optimal_cover_and_threshold(4, [(u, v) for u in range(4) for v in range(u + 1, 4)])["required_t"] == 2
