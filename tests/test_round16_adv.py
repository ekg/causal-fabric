"""Round-16 Stage-C C1 tensor-adv tests.

Checks audit determinism, manifest/claims schema, provenance, AST independence,
verdict ledger consistency, and representative exact audit helpers.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round16_adv import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round16_adv"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round16_adv.py"

ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
CLAIM_COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def test_ast_imports_only_stdlib_and_own_lane():
    allowed = "experiments.round16_adv"
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py", LANE_DIR / "__init__.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    assert root in sys.stdlib_module_names or root == "experiments", (path.name, alias.name)
                    if root == "experiments":
                        assert alias.name.startswith(allowed), (path.name, alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if node.level and node.level >= 1:
                    continue
                root = mod.split(".")[0]
                assert root in sys.stdlib_module_names or root == "experiments", (path.name, mod)
                if root == "experiments":
                    assert mod.startswith(allowed), (path.name, mod)
            elif isinstance(node, ast.Call):
                fn = node.func
                name = fn.id if isinstance(fn, ast.Name) else (fn.attr if isinstance(fn, ast.Attribute) else "")
                assert name not in ("__import__", "import_module", "exec", "eval"), (path.name, name)


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round16_adv"
    assert manifest["owner"] == "round16-tensor-adv"
    assert manifest["round"] == 16
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round16_adv.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round16_adv.py"
    required = {
        "experiments/round16_adv/__init__.py",
        "experiments/round16_adv/core.py",
        "experiments/round16_adv/run_all.py",
        "experiments/round16_adv/notes.md",
        "experiments/round16_adv/claims.tsv",
        "tests/test_round16_adv.py",
    }
    assert required <= set(manifest["source_sha256"])
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert _sha256(p) == want, rel


def test_claims_schema_and_owner():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert 12 <= len(rows) <= 20
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        assert r["id"] and not r["id"].startswith("R16")
        assert r["status"] in ALLOWED_STATUS, r["status"]
        assert r["owner"] == "round16-tensor-adv"
        assert r["round"] == "16"
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)
    assert any(r["status"] == "refuted" for r in rows)
    assert any(r["status"] == "independently reproduced" for r in rows)


def test_results_schema_checks_and_ledger(results):
    for key in ("lane", "owner", "round", "conventions", "provenance",
                "foundations_audit", "euclidean_chart_audit", "invariants_audit",
                "ca_lab_audit", "inverse_audit", "arithmetic_geom_audit",
                "separations_audit", "competitive_discovery_audit",
                "crosscheck_target_data", "verdict_ledger", "no_substitution_audit",
                "check_summary"):
        assert key in results, key
    assert results["lane"] == "round16_adv"
    assert results["owner"] == "round16-tensor-adv"
    assert results["round"] == 16
    cs = results["check_summary"]
    assert cs["total_checks"] == 123
    assert cs["failures"] == 0
    assert all(c["ok"] for c in cs["checks"])
    # provenance hashes current own files
    prov_hashes = results["provenance"]["sha256"]
    for rel in ("experiments/round16_adv/core.py", "experiments/round16_adv/run_all.py",
                "experiments/round16_adv/notes.md", "experiments/round16_adv/claims.tsv",
                "tests/test_round16_adv.py"):
        assert prov_hashes[rel] == _sha256(ROOT / rel), rel
    # all crosschecks true
    xc = results["crosscheck_target_data"]["checks"]
    assert all(xc.values()), xc
    # ledger summary consistency
    vl = results["verdict_ledger"]
    counts = vl["summary"]["verdict_counts"]
    assert sum(counts.values()) == len(vl["entries"]) == 173
    assert counts["refuted"] == 1
    assert counts["replicated"] == 84
    assert counts["replicated_with_qualification"] == 50
    assert counts["underdetermined"] == 38
    # key discrepancy entries present
    by_key = {(e["lane"], e["claim_id"]): e for e in vl["entries"]}
    assert by_key[("round16_invariants", "01")]["verdict"] == "replicated_with_qualification"
    assert by_key[("round16_arithmetic_geom", "C15")]["verdict"] == "replicated_with_qualification"
    assert by_key[("round16_ca_lab", "B1-12")]["verdict"] == "replicated_with_qualification"
    assert by_key[("round16_euclidean_chart", "18")]["verdict"] == "refuted"
    assert by_key[("round16_invariants", "14")]["verdict"] == "replicated_with_qualification"
    assert by_key[("round16_arithmetic_geom", "C07")]["verdict"] == "replicated_with_qualification"
    # Round-17 corrections recorded in audit results.
    d25 = results["separations_audit"]["d25_threshold_reclassification"]
    assert d25["value"] == 25
    assert d25["separation_certificate"] == "ordinary_sum_upper_bound"
    assert d25["actual_price_threshold_status"] == "open"
    assert "d=3" in d25["open_range"]
    ent = results["separations_audit"]["entropy_audit"]
    assert ent["no_one_bit_U2_claim_found_in_round16_text"] is True
    assert ent["preserved_Delta4_M2_entropies_bits"] == [2, 2, 2]
    assert ent["preserved_Y2_entropy_bits"] == 1
    # no-substitution classifications
    ns = results["no_substitution_audit"]
    assert ns and all(i["classification"] in ("pass", "needs_qualification", "refuted", "underdetermined") for i in ns)


def test_run_all_is_deterministic_and_matches_committed_json():
    committed = RESULTS_PATH.read_text(encoding="utf-8")
    rebuilt = json.dumps(run_all.build_results(), indent=2, sort_keys=True) + "\n"
    assert rebuilt == committed
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round16_adv.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert "wrote" in proc.stdout
    assert RESULTS_PATH.read_text(encoding="utf-8") == committed


def test_exact_helper_witnesses():
    # Fourier and harmonic values
    assert core._int_abs_cos_fourier(2) == Fraction(2, 3)
    assert core._int_abs_cos_fourier(4) == Fraction(-2, 15)
    assert core._int_abs_cos_fourier(3) == 0
    tri = core.convex_hull([(Fraction(0), Fraction(0)), (Fraction(3), Fraction(0)), (Fraction(0), Fraction(4))])
    assert core.int_h_harmonic(tri, 3, "cos") == Fraction(18, 25)
    assert core.int_h_harmonic(tri, 3, "sin") == Fraction(-24, 25)
    assert core.mean_width_points(tri) == 6
    # SNF witness
    assert core.snf_invariant_factors([[1, 1], [1, 1]]) == [1]
    assert core.snf_invariant_factors([[1, 0], [0, 2]]) == [1, 2]
    # Hyperdeterminant GHZ/W
    assert core._hyperdet_2x2x2({(0, 0, 0): Fraction(1), (1, 1, 1): Fraction(1)}) == 1
    W3 = {(1, 0, 0): Fraction(1), (0, 1, 0): Fraction(1), (0, 0, 1): Fraction(1)}
    assert core._hyperdet_2x2x2(W3) == 0
    # Polynomials over F2 / F3
    assert core._poly_mul([1, 1], [1, 1, 1], 2) == [1, 0, 0, 1]
    assert core._poly_mod([2, 0, 1], [1, 1], 3) == []
    # GF(2) nullspace / rank
    assert core.gf2_rank([0b11, 0b01], 2) == 2
    assert core.gf2_nullspace([0b11], 2) == [0b11]
    # Rank-one matrix example determinant witness
    assert core.det_int([[3, 1], [2, 5]]) == 13
