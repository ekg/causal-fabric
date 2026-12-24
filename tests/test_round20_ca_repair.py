"""Tests for the Round-20 CA repair lane ``round20_ca_repair`` (R20CAR-).

Exact arithmetic assertions only; no float certificates.  Checks schema,
manifest, determinism, no-sibling/no-random/no-clock imports, declared
conventions, repaired Proposition 6.1, repaired Theorem 6.2, nonlinear-layer
scope/counterexample, corrections ledger and manuscript consistency.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round20_ca_repair import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round20_ca_repair"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round20_ca_repair.py"
MANUSCRIPT_PATH = ROOT / "manuscript_cellular_spacetime.md"

CLAIM_COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]
CLAIM_IDS = [f"R20CAR-{i:02d}" for i in range(1, 11)]
ALLOWED_STATUS = {
    "proved", "proved+certified", "proved+declared", "proved+open",
    "proved+counterexample+recovered-text+open", "certified", "conditional",
    "open", "recovered-text",
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Structural / provenance / schema
# ---------------------------------------------------------------------------


def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round20_ca_repair"
    forbidden = {
        "random", "time", "datetime", "numpy", "scipy", "secrets",
        "itertools",
    }
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py",
                 LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name not in forbidden, (
                        f"forbidden import {alias.name} in {path.name}")
                    assert (not alias.name.startswith("experiments.")
                            or alias.name.startswith(allowed_lane)), (
                        f"sibling import {alias.name} in {path.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod not in forbidden, (
                    f"forbidden from-import {mod} in {path.name}")
                assert (not mod.startswith("experiments.")
                        or mod.startswith(allowed_lane)), (
                    f"sibling from-import {mod} in {path.name}")


def test_results_json_has_no_float_literals():
    def walk(node, path=""):
        assert not isinstance(node, float), f"float value at {path}"
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
    walk(json.loads(RESULTS_PATH.read_text(encoding="utf-8")))


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round20_ca_repair"
    assert manifest["owner"] == "round20-ca-repair"
    assert manifest["round"] == 20
    assert manifest["prefix"] == "R20CAR-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round20_ca_repair.run_all"
    assert manifest["test_command"] == (
        "python3 -m pytest -q tests/test_round20_ca_repair.py")
    assert manifest["all_checks_passed"] is True
    assert manifest["check_count"] == 6
    assert manifest["checks_passed"] == 6
    assert manifest["claim_count"] == 10
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
    for required in (
        "tests/test_round20_ca_repair.py",
        "experiments/round20_ca_repair/core.py",
        "experiments/round20_ca_repair/sections.py",
        "experiments/round20_ca_repair/run_all.py",
        "experiments/round20_ca_repair/notes.md",
        "experiments/round20_ca_repair/claims.tsv",
        "experiments/round20_ca_repair/__init__.py",
    ):
        assert required in manifest["source_sha256"]


def test_claims_ledger_schema():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 10
    assert [r["id"] for r in rows] == CLAIM_IDS
    for r in rows:
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round20-ca-repair"
        assert r["round"] == "20"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["strongest_objection"].strip()


def test_determinism_committed_results_equal_rebuild(results):
    rebuilt = run_all.rebuild_blob(run_all.build_results()).decode("utf-8")
    assert rebuilt == RESULTS_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Core exact arithmetic sanity
# ---------------------------------------------------------------------------


def test_core_rule150_order_and_group():
    p4 = core.rule150(4)
    assert p4 == 0b1011
    assert core.is_unit(p4, 4) is True
    assert core.poly_pow_gf2(p4, 2, 4) == 1
    assert core.rule150_inverse(4) == p4
    assert core.order_rule150(4) == 2
    assert core.order_rule150(5) == 3
    assert core.order_rule150(7) == 7
    assert core.order_rule150(11) == 31
    assert core.is_unit(core.rule150(6), 6) is False
    table, d = core.canonical_group(4)
    assert d == 2 and len(table) == 8
    assert table[1] == (0, 0)
    assert table[p4] == (0, 1)
    assert table[1 << 2] == (2, 0)
    assert core.d1_formula_from_canonical(2, 1, 4) == 3


def test_core_tau_and_gap_samples():
    for n in (4, 5, 6, 7, 8):
        p = core.rule150(n)
        if n % 3 == 0:
            assert core.is_unit(p, n) is False
            continue
        d = core.order_rule150(n)
        assert core.rev(p, n) == p
        for j in range(d):
            pj = core.poly_pow_gf2(p, j, n)
            t = core.tau(pj, n)
            assert t == core.poly_pow_gf2(p, (-j) % d, n)
            assert core.d1_bfs(n)[t] - core.d1_bfs(n)[pj] == (
                ((-j) % d) - j)


def test_core_theorem62_support_and_normalization():
    for k in (2, 4, 5, 7, 8, 10, 11):
        n = 4 * k
        p = core.rule150(n)
        q = core.decimation(p, 2 * k - 1, n)
        prod = core.poly_mul_gf2(p, q, n)
        assert core.support_list(prod, n) == core.linear_defect_product_support(k)
        assert core.weight(prod) == 7
        units = core.units_mod(n)
        xs = {core.normalized_decimation(k, u) for u in units}
        expected = {x for x in range(1, k) if core.gcd(x, n) == 1}
        assert xs == expected
        assert k not in xs
        for x in xs:
            E = core.mask(core.E_x_support(k, x), n)
            assert core.signed_radius(E, n) == 2 * k - x
            g_formula, branch = core.gap_formula_for_x(k, x)
            assert core.largest_gap(core.E_x_support(k, x), n) == g_formula
            assert branch in ("A", "B")


# ---------------------------------------------------------------------------
# Repaired Proposition 6.1
# ---------------------------------------------------------------------------


def test_proposition61_and_cap_ledger(results):
    p = results["proposition61"]
    assert p["failure_count"] == 0
    assert p["all_ok"] is True
    assert len(p["order_rows"]) == 28
    assert len(p["canonical_rows"]) == 17
    assert len(p["bfs_rows"]) == 13
    assert len(p["tau_rows"]) == 25
    assert len(p["multiples_of_three_rows"]) == 8
    # n=4 special row
    n4 = p["special_n4"]
    assert n4["d_4"] == 2
    assert n4["P4_equals_Q4"] is True
    assert n4["D1_P4"] == 1 and n4["D1_Q4"] == 1
    assert n4["tau_gap_j1"] == 0
    assert n4["max_D1"] == 3
    # 3|n degenerate row n=6
    row6 = [r for r in p["multiples_of_three_rows"] if r["n"] == 6][0]
    assert row6["P_n_unit"] is False
    assert row6["d_n_convention"] == 1
    assert row6["shifts_only"] is True
    # canonical/intersection samples
    row11 = [r for r in p["canonical_rows"] if r["n"] == 11][0]
    assert row11["d_n"] == 31
    assert row11["group_size"] == 11 * 31
    assert row11["intersection_only_identity"] is True
    assert row11["powers_symmetric"] is True
    # tau gap samples: n=4 and n=7, and 3|n row
    t4 = [r for r in p["tau_rows"] if r["n"] == 4][0]
    assert t4["d_n"] == 2
    assert t4["gaps"] == [0, 0]
    assert t4["max_abs_gap"] == 0
    t7 = [r for r in p["tau_rows"] if r["n"] == 7][0]
    assert t7["d_n"] == 7
    assert t7["gaps"] == [0, 5, 3, 1, -1, -3, -5]
    assert t7["max_abs_gap"] == 5
    assert t7["max_signed_gap"] == 5
    assert t7["direct_tau_ok"] is True
    t6 = [r for r in p["tau_rows"] if r["n"] == 6][0]
    assert t6["d_n"] == 1 and t6["gaps"] == [0]
    assert t6["max_abs_gap"] == 0
    # BFS samples
    b7 = [r for r in p["bfs_rows"] if r["n"] == 7][0]
    assert b7["bfs_size"] == 49 and b7["max_D1"] == 9
    b4 = [r for r in p["bfs_rows"] if r["n"] == 4][0]
    assert b4["bfs_size"] == 8 and b4["max_D1"] == 3


# ---------------------------------------------------------------------------
# Repaired Theorem 6.2
# ---------------------------------------------------------------------------


def test_theorem62_rows_and_endpoints(results):
    t = results["theorem62"]
    assert t["failure_count"] == 0
    assert t["all_ok"] is True
    assert t["row_count"] == 33
    by_k = {r["k"]: r for r in t["rows"]}
    expected = {
        2: {"n": 8, "R_circ": 3, "R_tw": 3, "ell_star": 7, "defect": 1,
            "xmax": 1, "rc_argmin": [1], "rt_argmin": [1]},
        4: {"n": 16, "R_circ": 5, "R_tw": 5, "ell_star": 11, "defect": 3,
            "xmax": 3, "rc_argmin": [3], "rt_argmin": [3]},
        5: {"n": 20, "R_circ": 7, "R_tw": 7, "ell_star": 14, "defect": 5,
            "xmax": 3, "rc_argmin": [3], "rt_argmin": [1, 3]},
        7: {"n": 28, "R_circ": 9, "R_tw": 9, "ell_star": 18, "defect": 7,
            "xmax": 5, "rc_argmin": [5], "rt_argmin": [1, 5]},
        8: {"n": 32, "R_circ": 9, "R_tw": 9, "ell_star": 19, "defect": 7,
            "xmax": 7, "rc_argmin": [7], "rt_argmin": [7]},
        10: {"n": 40, "R_circ": 11, "R_tw": 11, "ell_star": 23, "defect": 9,
             "xmax": 9, "rc_argmin": [9], "rt_argmin": [9]},
        11: {"n": 44, "R_circ": 13, "R_tw": 13, "ell_star": 26, "defect": 11,
             "xmax": 9, "rc_argmin": [9], "rt_argmin": [1, 9]},
    }
    for k, e in expected.items():
        r = by_k[k]
        assert r["n"] == e["n"]
        assert r["R_circ"] == e["R_circ"]
        assert r["R_tw"] == e["R_tw"]
        assert r["ell_star"] == e["ell_star"]
        assert r["defect_R_circ"] == e["defect"]
        assert r["defect_R_tw"] == e["defect"]
        assert r["largest_unit_le_k"] == e["xmax"]
        assert r["R_circ_argmin_x"] == e["rc_argmin"]
        assert r["R_tw_argmin_x"] == e["rt_argmin"]
        assert r["support_ok"] and r["normalization_ok"] and r["ok"]
        assert r["Lambda"] == 3
    # k=5 branch-A special: x=3=k-2 still lies left of 2k/3
    r5 = by_k[5]
    x3 = [p for p in r5["per_x"] if p["x"] == 3][0]
    assert x3["branch"] == "A"
    assert x3["largest_gap"] == 6
    assert x3["ell_x"] == 15
    x1 = [p for p in r5["per_x"] if p["x"] == 1][0]
    assert x1["largest_gap"] == 7
    assert x1["ell_x"] == 14
    # normalized unit sets
    assert by_k[10]["normalized_units"] == [1, 3, 7, 9]
    assert by_k[5]["normalized_units"] == [1, 3]
    assert by_k[2]["normalized_units"] == [1]
    # every row exact defect and n-form
    for r in t["rows"]:
        expected_defect = r["k"] - 1 if r["k"] % 2 == 0 else r["k"]
        assert r["defect_R_circ"] == expected_defect
        assert r["defect_R_tw"] == expected_defect
        assert r["defect_n_form"] == r["n"] // 4 - (1 if r["k"] % 2 == 0 else 0)
        assert r["R_circ"] == r["R_tw"]
        assert r["R_circ"] == r["R_circ_expected"]
        assert r["R_tw"] == r["R_tw_expected"]
        assert r["ell_star"] == r["ell_star_expected"]


# ---------------------------------------------------------------------------
# Nonlinear-layer scope, counterexample, corrections ledger, manuscript
# ---------------------------------------------------------------------------


def test_nonlinear_scope_and_counterexample(results):
    nls = results["nonlinear_scope"]
    assert nls["failure_count"] == 0
    assert nls["all_ok"] is True
    ce = nls["counterexample"]
    assert ce["rule"] == 105
    assert ce["n"] == 5
    assert ce["is_gf2_linear"] is False
    assert ce["maps_zero_to_zero"] is False
    assert ce["in_G_n"] is False
    assert ce["deterministic_radius_one_depth"] == 1
    assert ce["linear_word_length_defined"] is False
    assert ce["ok"] is True
    # library rows: n=5 has 4 units including identity; n=6 has 3
    lib5 = [r for r in nls["library_rows"] if r["n"] == 5][0]
    assert lib5["ok"] is True and len(lib5["unit_masks"]) == 4
    lib6 = [r for r in nls["library_rows"] if r["n"] == 6][0]
    assert lib6["ok"] is True and len(lib6["unit_masks"]) == 3
    d1 = {r["n"]: r for r in nls["d1_rows"]}
    assert d1[5]["D1_Q_n"] == 2 and d1[5]["rho_Q_n"] == 2
    assert d1[7]["D1_Q_n"] == 6 and d1[7]["rho_Q_n"] == 3
    assert d1[8]["D1_Q_n"] == 3 and d1[8]["rho_Q_n"] == 3
    assert d1[10]["D1_Q_n"] == 5 and d1[10]["rho_Q_n"] == 4
    assert d1[11]["D1_Q_n"] == 30 and d1[11]["rho_Q_n"] == 5
    for n in (5, 7, 8, 10):
        assert d1[n]["witness_composition_verified"] is True
        assert d1[n]["all_deterministic_exact_equals_D1"] is True
    assert d1[11]["recovered_pin"]["interval"] == [10, 30]
    assert d1[11]["witness_composition_verified"] is None
    assert d1[11]["all_deterministic_exact_equals_D1"] is None


def test_corrections_ledger_and_manuscript(results):
    corr = results["corrections_ledger"]
    assert corr["entry_count"] == 5
    assert corr["historical_claims_preserved"] is True
    by_id = {e["id"]: e for e in corr["entries"]}
    assert "((-j) mod d_n)-j" in by_id["C1"]["repaired_wording"]
    assert "commutativity alone" in by_id["C2"]["repaired_wording"].lower()
    assert "largest gap" in by_id["C3"]["repaired_wording"].lower()
    assert "rule 105" in by_id["C4"]["repaired_wording"].lower()
    assert "k-1=n/4-1" in by_id["C5"]["repaired_wording"]
    text = MANUSCRIPT_PATH.read_text(encoding="utf-8")
    joined = " ".join(text.lower().split())
    assert "round20_ca_repair" in text
    assert "((-j) mod d_n)-j" in text
    assert "unit admissibility" in joined
    assert "support expansion alone" in joined
    assert "D_1(tau p)-D_1(p) = d_n-2j,   max gap d_n-2 at (P_n,Q_n)" not in text
    assert "R18CC4-05" in text and "R18CMR-05" in text
