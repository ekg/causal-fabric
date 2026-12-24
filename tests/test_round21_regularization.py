"""Tests for Round-21 regularization taxonomy lane."""

from __future__ import annotations

import ast
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from fractions import Fraction

from experiments.round21_regularization import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round21_regularization"
RESULTS = LANE / "data" / "results.json"
MANIFEST = LANE / "manifest.json"


def _load():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def _checks():
    return {c["name"]: c for c in _load()["checks"]}


def test_schema_manifest_hygiene():
    res = _load(); man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert res["lane"] == "round21_regularization"
    assert res["owner"] == "round21-regularization"
    assert res["round"] == 21
    assert res["prefix"] == "R21REG-"
    assert res["baseline_commit"] == "d5e9a35"
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == len(res["checks"]) == 6
    assert man["results_sha256"] == hashlib.sha256(RESULTS.read_bytes()).hexdigest()
    assert man["results_bytes"] == RESULTS.stat().st_size
    assert man["claim_count"] == 6
    for rel, digest in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel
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
                        assert "round21_regularization" in mod
                        assert "round20" not in mod and "round19" not in mod


def test_three_types_and_certificates():
    c = _checks()
    atlas = c["atlas_typeI_bipartite_and_typeII_one_shot_gaps"]
    assert atlas["passed"]
    assert atlas["atlas_count"] == 52
    assert atlas["bipartite_count"] >= 10
    assert atlas["positive_one_shot_gap_rows_n_le_4"][0]["n"] == 4
    assert atlas["positive_one_shot_gap_rows_n_le_4"][0]["one_shot_gap_bits"] == "1"
    cl = c["clique_typeII_vs_typeIII_product_form"]
    assert cl["passed"]
    assert all(r["regularized_gap_at_threshold"] == "0" for r in cl["clique_taxonomy_rows"])
    assert all(r["product_form_gap_bits"] == r["t"] * (r["m"] - 3)
               for r in cl["product_form_rows"])
    pf = c["product_form_equivalence_certificates"]
    assert pf["passed"] and all(r["ok"] for r in pf["rows"])
    star = c["constants_forbidden_star_additive_survival"]
    assert star["passed"]
    assert all(r["gap_vs_lp"] == r["k"] - 1 for r in star["rows"])
    assert all(r["normalized_gap"] == str(Fraction(r["k"] - 1, r["t"]))
               for r in star["rows"])


def test_core_assertions_and_determinism():
    assert len(core.P4) == 15
    assert core.is_bipartite(3, [(0, 1), (1, 2)]) is True
    assert core.is_bipartite(3, [(0, 1), (1, 2), (0, 2)]) is False
    assert core.bits_of_power2(32) == 5
    assert core.ceil_log2(5) == 3
    before = RESULTS.read_bytes()
    proc = subprocess.run([sys.executable, "-m", "experiments.round21_regularization.run_all"],
                          cwd=str(ROOT), capture_output=True, text=True, check=True)
    assert "results_sha256" in proc.stdout
    assert RESULTS.read_bytes() == before
