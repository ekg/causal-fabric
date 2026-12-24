"""Tests for Round-18 lane `round18_coherent_algebra`."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_coherent_algebra import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_coherent_algebra"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def _ast_float_or_forbidden(path: Path):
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
    assert RESULTS["lane"] == "round18_coherent_algebra"
    assert RESULTS["owner"] == "round18-coherent-algebra"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18CALG-"
    assert RESULTS["command"] == "python3 -m experiments.round18_coherent_algebra.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_coherent_algebra.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_coherent_algebra.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 14
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]
    assert len(rebuilt) == MANIFEST["results_bytes"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 14
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0].startswith("R18CALG-")
        assert r[7] == "round18-coherent-algebra"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "conjectural/open", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    assert "Fraction(" not in json.dumps(RESULTS)
    for rel in ["experiments/round18_coherent_algebra/__init__.py",
                "experiments/round18_coherent_algebra/core.py",
                "experiments/round18_coherent_algebra/sections.py",
                "experiments/round18_coherent_algebra/run_all.py",
                "tests/test_round18_coherent_algebra.py"]:
        floats, bad_imports = _ast_float_or_forbidden(ROOT / rel)
        assert not floats, rel
        assert not bad_imports, (rel, bad_imports)
    for rel in ["experiments/round18_coherent_algebra/__init__.py",
                "experiments/round18_coherent_algebra/core.py",
                "experiments/round18_coherent_algebra/sections.py",
                "experiments/round18_coherent_algebra/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round18_coherent_algebra/core.py",
                "experiments/round18_coherent_algebra/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
        assert "import experiments" not in text
    notes = (LANE / "notes.md").read_text()
    assert "my0srcra3u0kkd" in notes
    assert "my0sxjfsmcj2tx" in notes
    assert "https://arxiv.org/abs/1709.07851" in notes
    assert "https://arxiv.org/abs/2002.09472" in notes
    assert "https://arxiv.org/abs/1605.08416" in notes
    assert "hexagon:2612.04515v1" in notes
    assert "Theorem 2.4" in notes
    assert "Theorem 3.30" in notes


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 9
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_targets_and_equivalence_independent():
    expected = [4, 13, 46, 163, 582, 2076, 7415, 26483]
    got = []
    for n in range(1, 9):
        r = 1
        while not (16 ** n * r ** 3 > 729 ** n):
            r += 1
        got.append(r)
        assert core.target_n(n) == r
        assert RESULTS["targets"][n - 1]["target"] == r
    assert got == expected
    for row in RESULTS["targets"]:
        n = row["n"]
        t = row["target"]
        assert row["strict_upper_inequality_ok"] is True
        assert row["previous_integer_inequality_ok"] is True
        assert 16 ** n * t ** 3 > 729 ** n
        assert 16 ** n * (t - 1) ** 3 <= 729 ** n
        D = 4 ** n
        assert row["local_dim_D"] == D
        assert row["D_equals_target"] == (D == t)
        assert row["D_strictly_above_target"] == (D > t)
    assert RESULTS["targets"][0]["D_equals_target"] is True
    assert all(r["D_strictly_above_target"] for r in RESULTS["targets"][1:])


def test_quadratic_bound_and_mm_witnesses_independent():
    # independent arithmetic evaluation of the integer refinement bound
    for r in (2, 4, 8, 16, 32, 64):
        best = None
        for j in range(r + 1):
            num = r * (j * (j + 1) + (r + 1 - j) * (r - j))
            ub = num // (r + 1)
            if best is None or ub < best:
                best = ub
        assert best == r * (r + 1) // 2 - 1
        assert core.quadratic_integer_refinement_bound(r) == best
        assert core.strict_even_square_bound(r) == best
    # exact small values and upper windows
    tbl = {rec["r"]: rec for rec in RESULTS["quadratic_subrank_bound"]["mm_bound_table"]}
    assert tbl[2]["effective_upper"] == 2 and tbl[2]["constructive_lower"] == 2
    assert tbl[3]["effective_upper"] == 6 and tbl[3]["constructive_lower"] == 6
    assert tbl[4]["effective_upper"] == 9 and tbl[4]["constructive_lower"] == 9
    assert tbl[8]["effective_upper"] == 35 and tbl[8]["constructive_lower"] == 21
    assert tbl[16]["effective_upper"] == 135 and tbl[16]["constructive_lower"] == 45
    assert tbl[32]["effective_upper"] == 527 and tbl[32]["constructive_lower"] == 93
    assert tbl[64]["effective_upper"] == 2079 and tbl[64]["constructive_lower"] == 189
    # independent matching check from the derangement formula
    for r in (2, 3, 4, 8, 16, 32):
        triples = core.mm_witness_triples(r)
        L0 = [(p, q) for p, q, s in triples]
        L1 = [(q, s) for p, q, s in triples]
        L2 = [(s, p) for p, q, s in triples]
        assert len(L0) == len(L1) == len(L2)
        assert len(set(L0)) == len(L0)
        assert len(set(L1)) == len(L1)
        assert len(set(L2)) == len(L2)
        assert core.verify_mm_witness_matching(r)["is_matching"] is True
    for r in (2, 3, 4, 8):
        assert core.verify_mm_witness_sparse_restriction(r)["restricts_to_diagonal_exactly"] is True


def test_verdict_table_and_obstructions_independent():
    rows = {r["n"]: r for r in RESULTS["target_verdicts"]}
    pauli_upper = {1: 2, 2: 9, 3: 35, 4: 135, 5: 527, 6: 2079, 7: 8255, 8: 32895}
    trivial_upper = {1: 3, 2: 15, 3: 63, 4: 255, 5: 1023,
                     6: 4095, 7: 16383, 8: 65535}
    for n in range(1, 9):
        t = core.target_n(n)
        m = 2 ** n
        up_p = 2 ** (n - 1) * (2 ** n + 1) - 1
        assert up_p == pauli_upper[n] == m * (m + 1) // 2 - 1
        assert rows[n]["pauli_upper"] == up_p
        assert rows[n]["trivial_upper"] == 4 ** n - 1 == trivial_upper[n]
        assert rows[n]["status"]["pauli"] == ("obstructed" if up_p < t else "open")
        assert rows[n]["status"]["trivial"] == (
            "obstructed" if 4 ** n - 1 < t else "open")
    for n in (1, 2, 3, 4, 5):
        assert rows[n]["pauli_target_obstructed"] is True
        assert rows[n]["pauli_upper"] < rows[n]["target"]
    for n in (6, 7, 8):
        assert rows[n]["pauli_target_obstructed"] is False
    assert rows[6]["pauli_margin_upper_minus_target"] == 3
    assert [n for n in range(1, 9) if rows[n]["trivial_target_obstructed"]] == [1]


def test_boxes_support_and_flattenings_independent():
    for kind in ("trivial", "pauli"):
        b1 = core.restrict_box_certificate(kind, 1, [0, 1], [0, 2], [0, 3], [0, 3])
        assert b1["inside_count"] == 2 and b1["restricts_to_unit_r"]
        b2 = core.restrict_box_certificate(
            kind, 2, [0, 1, 4, 6, 9, 10], [0, 2, 8, 11, 14, 15],
            [0, 3, 5, 7, 12, 13], [0, 3, 5, 7, 12, 13])
        assert b2["inside_count"] == 6 and b2["restricts_to_unit_r"]
        assert b2["coeffs"] == ([1, 1, 1, 1, 1, 1] if kind == "trivial"
                                else [1, 1, 1, -1, -1, 1])
    for kind in ("trivial", "pauli"):
        for n in (1, 2, 3):
            s = core.support_certificate(kind, n)
            assert s["support_size"] == 16 ** n
            assert s["support_size_ok"] and s["third_equals_fourth"]
            assert s["each_coordinate_uniform_count_D"] and s["all_coefficients_nonzero"]
            f = core.flattening_structural_certificate(kind, n)
            D = 4 ** n
            assert f["singleton_rank"] == D
            assert f["crossing_02_13_rank"] == D * D
            assert f["cut_01_23_rank"] == D
            assert f["crossing_02_13_weighted_permutation_ok"]
        for n in (1, 2):
            assert core.marginal_certificate(kind, n)["all_marginals_over_D_equal_D"]


def test_fourier_and_basis_diagnostics_independent():
    H = core.H4()
    H2 = core.matrix_mul_int(H, H)
    assert all(H2[i][j] == (4 if i == j else 0) for i in range(4) for j in range(4))
    triv = core.basis_transform_n1("trivial", "fourier")
    paul = core.basis_transform_n1("pauli", "fourier")
    assert triv["support_size"] == 16
    assert triv["coefficient_distribution"] == {"16": 16}
    assert paul["support_size"] == 64
    assert paul["coefficient_distribution"] == {"-8": 16, "8": 48}
    bm = RESULTS["structured_basis_diagnostics"]["box_max_n1"]
    assert bm["trivial_standard"]["max_matching_size"] == 2
    assert bm["pauli_standard"]["max_matching_size"] == 2
    assert bm["trivial_fourier"]["max_matching_size"] == 2
    assert bm["pauli_fourier"]["max_matching_size"] == 1
    assert bm["trivial_standard"]["reduced_optimal_box_count"] == 48
    assert bm["pauli_fourier"]["raw_optimal_box_count"] == 4992
    assert bm["pauli_fourier"]["reduced_optimal_box_count"] == 64
    fr = RESULTS["structured_basis_diagnostics"]["fourier_report"]
    assert fr["n2"]["trivial"]["support_size"] == 256
    assert fr["n2"]["pauli"]["support_size"] == 4096
    assert fr["n2"]["pauli"]["coefficient_distribution"] == {"-64": 1536, "64": 2560}
    pb = core.pauli_basis_four_party_n1()
    assert pb["trivial"]["support_size"] == 16
    assert pb["pauli"]["support_size"] == 64
    assert all(s == 4 for s in pb["pauli"]["projection_sizes"])


def test_class_k_and_pauli_algebra_independent():
    c1 = core.pauli_algebra_certificate(1)
    c2 = core.pauli_algebra_certificate(2)
    assert c1["products_checked"] == 16 and c1["product_violations"] == 0
    assert c2["products_checked"] == 256 and c2["product_violations"] == 0
    assert c1["linear_independence_rank"] == 4
    assert c2["linear_independence_rank"] == 16
    assert c1["cocycle_violations"] == 0 and c2["cocycle_violations"] == 0
    gl = core.structure_tensor_gl_certificate_n1()
    assert gl["support_size"] == 8 and gl["all_coefficients_four"]
    assert gl["equals_four_times_transposed_output_M2"]
    ck = core.class_k_certificate()
    for nkey in ("n1", "n2"):
        for kind in ("trivial", "pauli"):
            rec = ck["balanced_marginals"][nkey][kind]["marginal_certificate"]
            assert rec["all_marginals_over_D_equal_D"]
    for rec in ck["projection_sizes_by_basis_n1"].values():
        assert rec["all_projection_sizes_equal_D4"]
    for ex in ck["theta_examples"]:
        assert ex["equals_log2_D"] and ex["sum_theta"] == "1"
    assert "D=4 equals target_1=4" in ck["n1_target_equality_correction"]


def test_lower_bounds_and_open_scope():
    for n in range(1, 9):
        best = 0
        for b in range(0, n // 2 + 1):
            a = n - 2 * b
            val = 2 ** a * 6 ** b
            if val > best:
                best = val
        rec = RESULTS["lower_bound_certificates"]["certified_lower_from_boxes"][n - 1]
        assert rec["n"] == n
        assert rec["lower"] == best
    assert len(RESULTS["open_ledger"]) >= 8
    assert len(RESULTS["residual_risks"]) >= 4
    assert "unrefereed" in " ".join(RESULTS["residual_risks"]).lower()
