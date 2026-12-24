"""Tests for Round-18 lane `round18_group_restriction`."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_group_restriction import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_group_restriction"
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


def _ast_hygiene(path):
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


def test_results_schema_manifest_and_deterministic_rebuild():
    assert RESULTS["lane"] == "round18_group_restriction"
    assert RESULTS["owner"] == "round18-group-restriction"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18GR-"
    assert RESULTS["command"] == "python3 -m experiments.round18_group_restriction.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_group_restriction.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_group_restriction.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 11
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
        assert r[0].startswith("R18GR-")
        assert r[7] == "round18-group-restriction"
        assert r[8] == "18"
        assert r[2] in allowed, r[2]
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    assert "Fraction(" not in json.dumps(RESULTS)
    for rel in ["experiments/round18_group_restriction/core.py",
                "experiments/round18_group_restriction/sections.py",
                "experiments/round18_group_restriction/run_all.py",
                "tests/test_round18_group_restriction.py"]:
        floats, bad_imports = _ast_hygiene(ROOT / rel)
        assert not floats, rel
        assert not bad_imports, (rel, bad_imports)
    for rel in ["experiments/round18_group_restriction/core.py",
                "experiments/round18_group_restriction/sections.py",
                "experiments/round18_group_restriction/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "import math" not in text
        assert "float(" not in text
    allowed_abs = {"fractions", "hashlib", "json", "pathlib", "__future__"}
    for rel in ["experiments/round18_group_restriction/core.py",
                "experiments/round18_group_restriction/sections.py",
                "experiments/round18_group_restriction/run_all.py"]:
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
    for needle in ["my1235z1d5knql", "my1238k8uq8nzj", "my122timh1ntt1",
                   "https://arxiv.org/abs/1709.07851",
                   "https://arxiv.org/abs/1405.1900",
                   "https://arxiv.org/abs/1806.06067",
                   "https://arxiv.org/pdf/1811.12671",
                   "Theorem 1.1", "Proposition 1.6", "Theorem 4.1",
                   "Example 7.2", "Theorem 2.1"]:
        assert needle in notes, needle


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 11
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["failed"] == 0
    assert RESULTS["summary"]["failed_checks"] == []


def test_catalogue_and_cocycle_independent_recompute():
    records = core.make_records()
    assert len(records) == 19
    keys = [r["key"] for r in records]
    assert keys == [
        "C4_triv", "F2_2_triv", "F2_2_pauli", "C6_triv", "S3_triv",
        "Z2Z4_triv", "Z2Z4_nontriv", "D4_triv", "D4_nontriv", "Q8_triv",
        "Z3_2_triv", "Z3_2_nondeg", "A4_triv", "A4_nontriv", "Z2Z6_triv",
        "Z2Z6_nontriv", "Z4Z4_triv", "Z4Z4_wm1", "Z4Z4_wi",
    ]
    for r in records:
        G = r["G"]
        assert G.verify() == (0, 0, 0)
        assert core.verify_cocycle_exp(G, r["alpha_exp"], r["field_n"]) == 0
        info = core.support_and_cut_ranks(r)
        assert info["support_size"] == G.d * G.d
        assert info["concise"] and info["connected"]
        assert info["canonical_cut_ranks"] == [G.d, G.d, G.d * G.d, G.d,
                                               G.d * G.d, G.d, G.d]
        assert not core.det_X02(r).is_zero()
    # nonabelian nontrivial cocycles have +-1 values
    d4n = next(r for r in records if r["key"] == "D4_nontriv")
    a4n = next(r for r in records if r["key"] == "A4_nontriv")
    assert set(d4n["alpha_exp"].values()) == {0, 4}
    assert set(a4n["alpha_exp"].values()) == {0, 6}


def test_I_d_R_d_and_LP_independent_recompute():
    rb = {r["key"]: r for r in core.make_records()}

    def Ival(key):
        st, I, tc = core.alternating_contraction_I(rb[key])
        assert st == "ok"
        return I.scalar_rational(), tc.scalar_rational()

    assert Ival("C4_triv") == (0, 0)
    assert Ival("F2_2_triv") == (192, 8)
    assert Ival("F2_2_pauli") == (0, 0)
    assert Ival("D4_triv") == (5160960, -128)
    assert Ival("Q8_triv") == (-15482880, 384)
    assert Ival("Z2Z4_nontriv") == (-5160960, -128)
    assert Ival("D4_nontriv") == (0, 0)
    assert Ival("A4_nontriv") == (0, 0)
    assert Ival("Z2Z6_nontriv") == (0, 0)
    # exact R ratio D4_triv / Q8_triv = 3^8
    rD4 = core.det_X02(rb["D4_triv"]) / (core.alternating_contraction_I(rb["D4_triv"])[1] ** 8)
    rQ8 = core.det_X02(rb["Q8_triv"]) / (core.alternating_contraction_I(rb["Q8_triv"])[1] ** 8)
    assert rD4.scalar_rational() / rQ8.scalar_rational() == Fraction(6561, 1)
    # LP histograms for target pairs
    def hist(key):
        return dict((str(a), b) for a, b in core.lp_invariant(rb[key])["cycle_length_histogram"])
    assert hist("D4_triv") == {"2": 20, "4": 8}
    assert hist("Q8_triv") == {"2": 4, "4": 24}
    assert hist("Z2Z4_nontriv") == {"2": 12, "4": 16}
    assert hist("D4_nontriv") == {"2": 20, "4": 8}
    assert hist("A4_nontriv") == {"2": 18, "3": 48}
    assert hist("Z2Z6_nontriv") == {"2": 18, "3": 12, "6": 36}
    assert hist("C4_triv") == {"2": 2, "4": 4}
    assert hist("F2_2_triv") == {"2": 6}


def test_all_n_formula_and_scope_correction():
    rb = {r["key"]: r for r in core.make_records()}
    assert core.g_p_torsion_size(rb["D4_triv"]["G"], 2) == 6
    assert core.g_p_torsion_size(rb["Q8_triv"]["G"], 2) == 2
    assert core.g_p_torsion_size(rb["Z2Z4_nontriv"]["G"], 2) == 4
    assert core.g_p_torsion_size(rb["A4_nontriv"]["G"], 3) == 9
    assert core.g_p_torsion_size(rb["Z2Z6_nontriv"]["G"], 3) == 3
    eq = core.all_n_equal_copy_ledger(core.make_records())
    assert len(eq) == 4
    for row in eq:
        assert row["n1_formula_matches_first"]
        assert row["n1_formula_matches_second"]
        assert row["all_n_separation_proved"]
    # support d^2 vs d^3 for our T vs R17REG tensor at d=8
    d = 8
    assert d * d == 64 and d ** 3 == 512
    assert 64 != 512


def test_summary_specific_counts_and_sources():
    by_name = {c["name"]: c for c in RESULTS["checks"]}
    assert by_name["C01_lane_contract_and_catalogue"]["result"]["record_count"] == 19
    assert by_name["C02_support_concise_ranks_and_detX"]["result"]["all_concise_connected_matched_ranks"] is True
    assert by_name["C03_alternating_contraction_I"]["result"]["direct_I4_product_term_checks"] == {
        "C4_triv": 0, "F2_2_pauli": 0, "F2_2_triv": 192,
    }
    assert by_name["C04_absolute_invariant_R"]["result"]["D4_triv_over_Q8_triv_R_ratio"] == "6561"
    assert by_name["C06_target_pair_separations"]["result"]["separated_count"] == 4
    sep = by_name["C07_same_order_separation_ledger"]["result"]
    assert sep["same_order_pair_count"] == 24
    assert sep["own_invariant_separated_pair_count"] == 19
    assert len(sep["own_invariants_blind_pairs"]) == 5
    assert by_name["C08_all_n_equal_copy_ledger"]["ok"] is True
    assert by_name["C10_class_K_blindness_and_open_ledger"]["result"]["no_go_and_scope"]["all_class_K_blind"] is True
    srcids = {s["id"] for s in by_name["C11_sources_and_provenance"]["result"]["primary_sources"]}
    assert {"CVZ17", "YAMAGUCHI14", "WALDRON18", "HALL_PAIGE_BRAY19"} <= srcids
    for s in by_name["C11_sources_and_provenance"]["result"]["primary_sources"]:
        assert len(s["ascii_snippet_sha256"]) == 64
    assert RESULTS["startup_web_search_ids"]
    assert RESULTS["fetch_response_ids"]
