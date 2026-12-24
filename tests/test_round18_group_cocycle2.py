"""Tests for Round-18 lane `round18_group_cocycle2`."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_group_cocycle2 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_group_cocycle2"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def _ast_float_or_forbidden(path):
    tree = ast.parse(path.read_text())
    floats = []
    bad_imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex)):
            floats.append(node.value)
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] in {"numpy", "scipy", "random", "time", "datetime", "math"}:
                    bad_imports.append(a.name)
        if isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if mod.split(".")[0] in {"numpy", "scipy", "random", "time", "datetime", "math"}:
                bad_imports.append(mod)
    return floats, bad_imports


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_group_cocycle2"
    assert RESULTS["owner"] == "round18-group-cocycle2"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18GC2-"
    assert RESULTS["command"] == "python3 -m experiments.round18_group_cocycle2.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_group_cocycle2.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_group_cocycle2.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 12
    assert MANIFEST["claim_count"] == 16
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]
    assert len(rebuilt) == MANIFEST["results_bytes"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 16
    seen = set()
    allowed = {"proved", "independently reproduced", "conditional", "open", "refuted"}
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0].startswith("R18GC2-")
        assert r[7] == "round18-group-cocycle2"
        assert r[8] == "18"
        assert r[2] in allowed, r[2]
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    assert "Fraction(" not in json.dumps(RESULTS)
    for rel in ["experiments/round18_group_cocycle2/core.py",
                "experiments/round18_group_cocycle2/sections.py",
                "experiments/round18_group_cocycle2/run_all.py",
                "tests/test_round18_group_cocycle2.py"]:
        floats, bad_imports = _ast_float_or_forbidden(ROOT / rel)
        assert not floats, rel
        assert not bad_imports, (rel, bad_imports)
    for rel in ["experiments/round18_group_cocycle2/core.py",
                "experiments/round18_group_cocycle2/sections.py",
                "experiments/round18_group_cocycle2/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "import math" not in text
        assert "float(" not in text
    allowed_abs = {"fractions", "hashlib", "json", "pathlib", "__future__"}
    for rel in ["experiments/round18_group_cocycle2/core.py",
                "experiments/round18_group_cocycle2/sections.py",
                "experiments/round18_group_cocycle2/run_all.py"]:
        tree = ast.parse((ROOT / rel).read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    assert a.name.split(".")[0] in allowed_abs, (rel, a.name)
            if isinstance(node, ast.ImportFrom):
                if node.level == 0:
                    assert (node.module or "").split(".")[0] in allowed_abs, (rel, node.module)
                else:
                    assert node.module in {None, "core", "sections"}, (rel, node.module)
    notes = (LANE / "notes.md").read_text()
    assert "my0zgob9qm86if" in notes
    assert "https://arxiv.org/abs/1806.06067" in notes
    assert "https://arxiv.org/abs/1709.07851" in notes
    assert "https://arxiv.org/abs/1405.1900" in notes
    assert "Theorem 4.1" in notes
    assert "Example 7.2" in notes


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 12
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["failed"] == 0


def test_catalogue_and_cocycle_independent_recompute():
    expected = [
        "C6_triv", "S3_triv", "Z2Z4_triv", "Z2Z4_nontriv", "D4_triv",
        "D4_nontriv", "Q8_triv", "A4_triv", "A4_nontriv", "Z2Z6_triv",
        "Z2Z6_nontriv", "Z4Z4_triv", "Z4Z4_wm1", "Z4Z4_wi",
    ]
    records = core.make_records()
    assert [r["key"] for r in records] == expected
    assert len(records) == 14
    for r in records:
        assert r["G"].verify()
        assert core.verify_cocycle(r["G"], r["alpha"], r["field_n"]) == 0
        gamma = core.inverse_cocycle(r["alpha"], r["field_n"])
        assert sum(core.check_rep(r["G"], r["alpha"], rp, r["field_n"])
                   for _, _, rp in r["reps_alpha"]) == 0
        assert sum(core.check_rep(r["G"], gamma, rp, r["field_n"])
                   for _, _, rp in r["reps_gamma"]) == 0
    # independent profile recomputation on two representative records
    for key in ("C6_triv", "Z2Z4_nontriv"):
        r = next(x for x in records if x["key"] == key)
        G, alpha, n, d = r["G"], r["alpha"], r["field_n"], r["G"].d
        T = core.tensor_T(G, alpha, n)
        A = core.tensor_A(G, alpha, n)
        repT = core.full_profile_report(T, [d] * 4, n)
        repA = core.full_profile_report(A, [d] * 3, n)
        assert repT["canonical_ranks"] == [d, d, d * d, d, d * d, d, d]
        assert repA["canonical_ranks"] == [d, d, d]
        assert repT["all_flat"] and repA["all_flat"]
        assert repT["balanced"] and repA["balanced"]
        assert repT["connected"] and repA["connected"]


def test_wedderburn_pt_and_determinant_independent_recompute():
    records = {r["key"]: r for r in core.make_records()}
    expected_blocks = {
        "C6_triv": [1, 1, 1, 1, 1, 1],
        "S3_triv": [1, 1, 2],
        "Z2Z4_nontriv": [2, 2],
        "D4_nontriv": [2, 2],
        "A4_triv": [1, 1, 1, 3],
        "A4_nontriv": [2, 2, 2],
        "Z2Z6_nontriv": [2, 2, 2],
        "Z4Z4_wm1": [2, 2, 2, 2],
        "Z4Z4_wi": [4],
    }
    for key, blocks in expected_blocks.items():
        r = records[key]
        G, alpha, n = r["G"], r["alpha"], r["field_n"]
        t = core.centre_dim(G, alpha, n)
        ms = core.degree_multisets(G.d, t)
        assert len(ms) == 1 and list(ms[0]) == blocks, (key, ms)
        pt = core.pt_rank_exact(G, alpha, n)
        assert pt == sum(b ** 4 for b in blocks), (key, pt)
    # determinant identity independent recomputation
    for key in ("S3_triv", "A4_nontriv", "Z4Z4_wi"):
        r = records[key]
        G, alpha, n, d = r["G"], r["alpha"], r["field_n"], r["G"].d
        out = core.determinant_formula_probe(
            G, alpha, r["reps_gamma"], n, [((3 * i + 1) % 7) + 1 for i in range(d)]
        )
        assert out["mid_identity_holds"] and out["full_identity_holds"]
        assert out["gamma_rep_violations"] == 0
    # quadratic block irreducibility representative checks
    r = records["A4_nontriv"]
    for nm, dg, rp in r["reps_alpha"]:
        if dg == 2:
            rk, _ = core.quadratic_form_rank(r["G"], rp, r["field_n"])
            assert rk == 4


def test_cohomology_rank_and_asymptotic_independent_recompute():
    G = core.dihedral4()
    out = core.gf2_cohomology(G)
    assert out["dim_Z2_f2"] == 8
    assert out["dim_B2_f2"] == 5
    assert out["dim_H2_f2"] == 3
    assert out["dim_Hom_G_F2"] == 2
    assert out["image_2torsion_dim"] == 1
    assert out["plus_minus_one_classes"] == 2

    G = core.alternating4()
    out = core.gf2_cohomology(G)
    assert out["dim_H2_f2"] == 1
    assert out["dim_Hom_G_F2"] == 0
    assert out["image_2torsion_dim"] == 1
    assert out["plus_minus_one_classes"] == 2

    G = core.abelian2(4, 4)
    out = core.gf2_cohomology(G)
    assert out["dim_Z2_f2"] == 16
    assert out["dim_B2_f2"] == 13
    assert out["dim_H2_f2"] == 3
    assert out["dim_Hom_G_F2"] == 2
    assert out["image_2torsion_dim"] == 1
    assert out["plus_minus_one_classes"] == 2

    # single-copy rank windows and asymptotic forms
    assert core.alder_strassen_window([1, 1, 2])["exact"] is True
    assert core.alder_strassen_window([1, 1, 2])["alder_strassen_lower"] == 9
    assert core.alder_strassen_window([2, 2, 2])["alder_strassen_lower"] == 21
    assert core.alder_strassen_window([1, 1, 1, 3])["exact"] is False
    assert core.alder_strassen_window([1, 1, 1, 3])["alder_strassen_lower"] == 20
    assert core.alder_strassen_window([4])["alder_strassen_lower"] == 31
    assert core.alder_strassen_window([4])["upper"] == 49
    assert sum(d * d for d in [1, 1, 2]) == 6
    assert sum(d * d for d in [2, 2, 2]) == 12


def test_summary_counts_and_source_provenance():
    by_name = {c["name"]: c for c in RESULTS["checks"]}
    assert by_name["C05_pt_rank_formula"]["ok"]
    assert len(by_name["C05_pt_rank_formula"]["records"]) == 14
    assert by_name["C06_twisted_frobenius_determinant"]["ok"]
    assert by_name["C07_cohomology_census"]["ok"]
    assert by_name["C08_single_copy_rank_ledger"]["same_order_rank_separated_pair_count"] == 15
    assert by_name["C09_asymptotic_spectral_ledger"]["same_order_distinct_Rtilde_form_pair_count"] == 17
    assert by_name["C10_separation_and_restriction_structure"]["pt_rank_separated_pair_count"] == 17
    assert by_name["C10_separation_and_restriction_structure"]["determinant_pattern_separated_pair_count"] == 17
    assert by_name["C10_separation_and_restriction_structure"]["unseparated_pair_count"] == 3
    assert RESULTS["startup_web_search_ids"]
    assert RESULTS["fetch_response_ids"]
    srcids = {s["id"] for s in by_name["C11_sources_and_novelty"]["primary_sources"]}
    assert {"WALDRON18", "CVZ17", "YAMAGUCHI14", "ALDER_STRASSEN81", "STRASSEN69"} <= srcids
    for s in by_name["C11_sources_and_novelty"]["primary_sources"]:
        if s["ascii_snippet"]:
            assert len(s["ascii_snippet_sha256"]) == 64
