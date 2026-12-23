"""Tests for the Round-17 Wave-2 lane ``adv`` adversarial audit."""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

import pytest

from experiments.round17_adv import core, run_all
from experiments.round17_adv import algebra as A

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_adv"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported",
                  "conjectural", "refuted"}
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
    allowed = "experiments.round17_adv"
    for path in LANE_DIR.glob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    assert root in sys.stdlib_module_names or root == "experiments", (path.name, alias.name)
                    if root == "experiments":
                        assert alias.name.startswith(allowed), (path.name, alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level >= 1:
                    continue
                mod = node.module or ""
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
    assert manifest["lane"] == "round17_adv"
    assert manifest["owner"] == "round17-tensor-adv"
    assert manifest["round"] == 17
    assert manifest["wave"] == 2
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round17_adv.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_adv.py"
    required = {
        "experiments/round17_adv/__init__.py",
        "experiments/round17_adv/algebra.py",
        "experiments/round17_adv/audit_foundations_diagonal.py",
        "experiments/round17_adv/audit_balanced_cw.py",
        "experiments/round17_adv/audit_stab_iso.py",
        "experiments/round17_adv/audit_func_inv_ca.py",
        "experiments/round17_adv/core.py",
        "experiments/round17_adv/run_all.py",
        "experiments/round17_adv/notes.md",
        "experiments/round17_adv/claims.tsv",
        "tests/test_round17_adv.py",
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
        assert r["id"] and not r["id"].startswith("R17")
        assert r["status"] in ALLOWED_STATUS, r["status"]
        assert r["owner"] == "round17-tensor-adv"
        assert r["round"] == "17"
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)
    assert any(r["status"] == "refuted" for r in rows)
    assert any(r["status"] == "independently reproduced" for r in rows)


def test_results_schema_checks_and_ledger(results):
    for key in ("lane", "owner", "round", "wave", "conventions", "provenance",
                "foundations_diagonal_audit", "balanced_cw_audit",
                "stabilizer_isospectral_audit", "functionals_inverse_ca_audit",
                "source_and_priority_audit", "round16_corrections_audit",
                "crosscheck_target_data", "verdict_ledger", "no_substitution_audit",
                "discrepancies_and_repairs", "open_risks", "check_summary"):
        assert key in results, key
    assert results["lane"] == "round17_adv"
    assert results["owner"] == "round17-tensor-adv"
    assert results["round"] == 17
    assert results["wave"] == 2
    cs = results["check_summary"]
    assert cs["total_checks"] == 94
    assert cs["failures"] == 0
    assert all(c["ok"] for c in cs["checks"])
    # provenance hashes current own files
    prov_hashes = results["provenance"]["provenance_sha256"]
    for rel in core.OWN_SOURCE_FILES:
        assert prov_hashes[rel] == _sha256(ROOT / rel), rel
    # crosschecks all true
    xc = results["crosscheck_target_data"]["checks"]
    assert xc and all(xc.values()), xc
    # ledger consistency
    vl = results["verdict_ledger"]
    counts = vl["summary"]["verdict_counts"]
    assert sum(counts.values()) == len(vl["entries"]) == 216
    assert counts["replicated"] == 100
    assert counts["replicated_with_qualification"] == 75
    assert counts["underdetermined"] == 41
    assert counts["refuted"] == 0
    assert vl["summary"]["round16_correction_entries"] == 27
    by_lane = vl["summary"]["by_lane"]
    assert by_lane["source"]["underdetermined"] == 41
    assert by_lane["round16_corrections"]["replicated"] == 27
    # corrections applied; discrepancies recorded; no-substitution nonempty
    assert results["round16_corrections_audit"]["matrix_count"] == 27
    assert results["round16_corrections_audit"]["failed_checks"] == []
    disc_ids = {d["id"] for d in results["discrepancies_and_repairs"]}
    assert {"D1", "D2", "D3", "D4", "D5", "D6"} <= disc_ids
    assert len(results["no_substitution_audit"]) >= 20
    # stale provenance detected in target Wave-1 snapshots
    stale = results["provenance"]["stale_provenance"]
    assert len(stale) >= 20
    assert "balanced" in {x["lane"] for x in stale}


def test_run_all_is_deterministic_and_matches_committed_json():
    committed = RESULTS_PATH.read_text(encoding="utf-8")
    manifest_committed = MANIFEST_PATH.read_text(encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round17_adv.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert "wrote" in proc.stdout
    assert RESULTS_PATH.read_text(encoding="utf-8") == committed
    assert MANIFEST_PATH.read_text(encoding="utf-8") == manifest_committed


def test_exact_helper_witnesses():
    # planar 3-4-5 harmonics and mean width
    tri = A.convex_hull([(F(0), F(0)), (F(3), F(0)), (F(0), F(4))])
    harm = A.polygon_support_integrals(tri, [3, 5, 7])
    assert harm["i0"] == 12
    assert harm[3] == (F(18, 25), F(-24, 25))
    assert harm[5] == (F(234, 625), F(88, 625))
    assert A.half_perimeter(tri) == 6
    # GF(2) rank / kernel
    assert A.gf2_rank_rows([0b11, 0b01]) == 2
    assert A.gf2_kernel_basis([0b11], 2) == [0b11]
    assert A.gf2_mat_transpose([0b11, 0b10], 2) == [0b01, 0b11]
    # charpoly and determinant
    M = [[F(1), F(2)], [F(0), F(3)]]
    assert A.charpoly_faddeev(M) == A.poly_from_roots([F(1), F(3)])
    assert A.det_q([[F(1), F(2)], [F(3), F(4)]]) == -2
    # Q(i) and Q23 arithmetic
    assert (A.Qi(0, 1) * A.Qi(0, 1)) == A.Qi(-1)
    x = A.q23(1, 1, 0, 0)
    assert A.q23_mul(x, A.q23_inv(x)) == A.q23(1, 0, 0, 0)
    # ECA bit convention
    assert core.AFI.eca_bit(204, 0, 1, 0) == 1
    assert core.AFI.eca_bit(204, 1, 0, 0) == 0
    # small 0/1 rank helper vs exact Fraction rank
    rows = [0b101, 0b011, 0b110]
    assert core.AFI.rank_01_rows(rows, 3) == 3      # exact Q rank
    assert A.gf2_rank_rows(rows) == 2               # mod-2 rank drops
    assert A.rank_q([[1, 0, 1], [1, 1, 0], [0, 1, 1]]) == 3
    # group direct indecomposability witnesses
    tables = core.ASI._group_tables()
    for name in ("Z8", "D4", "Q8"):
        tab, _ = tables[name]
        ok, e = core.ASI._check_group(tab)
        assert ok and e is not None
        indecomp, _ = core.ASI._directly_indecomposable(tab, e)
        assert indecomp
