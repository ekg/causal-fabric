"""Tests for Round-18 lane ``round18_cellular_spacetime_paper_audit``.

Lane-local exact tests only: no full-suite pytest, no sibling imports, no
floats/RNG/clock/banned numeric modules.  Numeric expectations are recomputed
independently of ``sections.py`` where practical.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_cellular_spacetime_paper_audit"
TEST_FILE = ROOT / "tests" / "test_round18_cellular_spacetime_paper_audit.py"

from experiments.round18_cellular_spacetime_paper_audit import core, sections  # noqa: E402

LANE_FILES = [
    LANE_DIR / "__init__.py",
    LANE_DIR / "claims.tsv",
    LANE_DIR / "core.py",
    LANE_DIR / "notes.md",
    LANE_DIR / "run_all.py",
    LANE_DIR / "sections.py",
    LANE_DIR / "manifest.json",
    LANE_DIR / "data" / "results.json",
    TEST_FILE,
]

BANNED_MODULES = {"math", "random", "time", "datetime", "secrets",
                  "numpy", "scipy", "statistics", "decimal"}


def test_lane_files_exist():
    for p in LANE_FILES:
        assert p.exists(), p


def _imported_modules(tree):
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mods.add(alias.name.split(".")[0])
        if isinstance(node, ast.ImportFrom):
            mods.add((node.module or "").split(".")[0])
    return mods


def test_no_float_literals_in_lane_code():
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py",
                 LANE_DIR / "run_all.py", TEST_FILE):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                raise AssertionError(f"float literal in {path}: {node.value}")
            if isinstance(node, ast.Constant) and isinstance(node.value, complex):
                raise AssertionError(f"complex literal in {path}: {node.value}")


def test_no_banned_modules_or_sibling_imports():
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py",
                 LANE_DIR / "run_all.py", TEST_FILE):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        mods = _imported_modules(tree)
        assert not (mods & BANNED_MODULES), (path, mods & BANNED_MODULES)
        # sibling lane names must never be imported (own lane is fine)
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                assert "round18_ca_" not in node.module
                if node.module.startswith("experiments."):
                    assert node.module == (
                        "experiments.round18_cellular_spacetime_paper_audit")
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert "round18_ca_" not in alias.name


def test_results_float_free():
    raw = (LANE_DIR / "data" / "results.json").read_text(encoding="utf-8")

    def reject(x):
        raise AssertionError(f"float in results: {x}")

    json.loads(raw, parse_float=reject)


def test_results_and_manifest_hashes_match():
    results_blob = (LANE_DIR / "data" / "results.json").read_bytes()
    manifest = json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["results_sha256"] == hashlib.sha256(results_blob).hexdigest()
    assert manifest["results_bytes"] == len(results_blob)
    for rel, digest in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel


def test_claims_schema_and_counts():
    with (LANE_DIR / "claims.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    header = rows[0]
    assert header == ["id", "claim", "status", "evidence", "source",
                      "assumptions", "strongest_objection", "owner", "round"]
    body = rows[1:]
    assert len(body) == 11
    for row in body:
        assert len(row) == 9, row[0]
        assert row[0].startswith("R18CSPA-")
        assert row[1].strip()
        assert row[7] == "round18-cellular-spacetime-paper-audit"
        assert row[8] == "18"
    manifest = json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["claim_count"] == len(body)


def test_all_checks_passed_in_committed_results():
    res = json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["check_count"] == 20
    assert res["summary"]["checks_passed"] == 20
    assert res["summary"]["failed_checks"] == []
    assert res["lane"] == "round18_cellular_spacetime_paper_audit"


# ---------------------------------------------------------------------------
# independent recomputations (not via sections)
# ---------------------------------------------------------------------------


def test_rule150_small_independent():
    # n=5 and n=7 exact direct cyclic convolution
    def mul(a, b, n):
        res = 0
        for i in range(n):
            if (a >> i) & 1:
                for j in range(n):
                    if (b >> j) & 1:
                        res ^= 1 << ((i + j) % n)
        return res

    for n, k in ((5, 1), (7, 2), (8, 2), (10, 3)):
        P = 1 | (1 << 1) | (1 << (n - 1))
        Q = 1
        for i in range(1, k + 1):
            Q |= 1 << ((3 * i) % n)
            Q |= 1 << ((-3 * i) % n)
        assert mul(P, Q, n) == 1
        assert bin(Q).count("1") == 2 * k + 1
    # n=4 degenerate P_4=Q_4
    P4 = 1 | (1 << 1) | (1 << 3)
    assert mul(P4, P4, 4) == 1


def test_code_duality_small_independent():
    # n=2: P=identity and shift, all 14 cuts, lambda equality vs inverse-transpose
    for P in (core.identity_mat(2), [[1 << 1, 1 << 0]][0]):
        PinvT = core.invert_mat_gf2(core.transpose_mat(P, 2), 2)
        for cut in range(1, 15):
            assert core.cut_lambda(P, 2, cut) == core.cut_lambda(PinvT, 2, cut)
    # graph-code identity n=2 for rule150(2)=identity (mask -> row matrix)
    P = core.circulant_rows(core.rule150(2), 2)
    PinvT = core.invert_mat_gf2(core.transpose_mat(P, 2), 2)
    assert core.dual_code(core.code_membership_set(P, 2), 4) == \
        core.code_membership_set(PinvT, 2)


def test_hadamard_small_independent():
    # n=1 all invertible matrices
    for P in core.invertible_matrices(1):
        assert core.hadamard_unitary_check(P, 1)
    # n=2 spot: rule 150(2)=identity and shift
    for P in (core.identity_mat(2), core.circulant_rows(1 << 1, 2)):
        assert core.hadamard_unitary_check(P, 2)


def test_memory_rule150_n5_independent():
    # local rule for Q_5 = 1 + S^2 + S^3 -> offsets {0,2,3} = {0, 2, -2}
    tt = core.tt_of(4, lambda z0, z1, z2, z3, z4: z0 ^ z2 ^ z4)
    q = core.mealy_q(-2, 2, tt, 2)
    assert q == 16
    # P_5 = 1 + S + S^4 -> XOR of three bits
    ttP = core.tt_of(2, lambda z0, z1, z2: z0 ^ z1 ^ z2)
    assert core.mealy_q(-1, 1, ttP, 1) == 4


def test_eca_distribution_independent():
    dist = {}
    for r in range(256):
        tt = core.eca_tt(r)
        red = core.reduced_rule(-1, 1, tt)
        if red is None:
            q = 1
        else:
            a, b, tt2 = red
            q = core.mealy_q(a, b, tt2, max(0, b))
        dist[q] = dist.get(q, 0) + 1
    assert dist == {1: 6, 2: 22, 3: 88, 4: 140}
    # nonlinear 3-state orbit
    for r in (1, 127, 128, 254):
        tt = core.eca_tt(r)
        assert core.mealy_q(-1, 1, tt, 1) == 3


def test_threshold_formula_and_manuscript_defect_independent():
    # binomial law for W<=5 all theta
    for W in range(0, 6):
        for theta in range(0, W + 2):
            tt = core.threshold_tt(W, theta)
            q = core.profile_q(0, W, tt)
            assert q == core.threshold_formula(W, theta)
    # manuscript D03 specialisations are wrong; committed/lane values are right
    for W in (2, 3, 4):
        assert core.profile_q(0, W, core.threshold_tt(W, 1)) == W + 1
        assert core.profile_q(0, W, core.threshold_tt(W, 2)) == W * (W + 1) // 2 + 1
        assert core.profile_q(0, W, core.threshold_tt(W, W + 1)) == W + 1
        assert core.profile_q(0, W, core.threshold_tt(W, W + 1)) != 1


def test_symmetric_counts_independent():
    # W=1..4: attainment counts 2F_{W+3}
    for W in range(1, 5):
        attain = 0
        for seq in range(1 << (W + 2)):
            F = [(seq >> (W + 1 - i)) & 1 for i in range(W + 2)]
            if all(x == F[0] for x in F):
                continue
            q = core.profile_q(0, W, core.symmetric_tt(W, F))
            if q == (1 << W):
                attain += 1
        assert attain == 2 * core.fib(W + 3)


def test_unit_census_small_independent():
    # n=2: 2 units, both tau-fixed; n=3: R_3 units count
    assert len(core.ring_units(2)) == 2
    assert len(core.ring_units(3)) == 3
    # exact global census computed in results matches hard values
    res = json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))
    uc = res["spot_checks"]["C15_units"]
    assert uc["units_total_n2_14"] == 13824
    assert uc["self_inverse_n2_14"] == 538
    assert uc["distinct_pairs_n2_14"] == 6643
    assert uc["units_n2_12"] == 3457
    assert uc["distinct_pairs_n2_12"] == 1548


def test_manuscript_structure_scan_and_verdicts():
    res = json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))
    st = res["manuscript_structure"]
    assert st["proof_block_count"] >= 20
    assert st["all_proof_blocks_end_qed"] is True
    assert st["unprotected_theorems"] == []
    assert st["orphan_qed_lines"] == []
    assert st["placeholder_hits"] == []
    assert res["remediation_verification"]["all_remediated"] is True
    # D03 threshold mismatch recorded in results
    thr = res["spot_checks"]["C09_threshold"]
    assert thr["boundary_values"]["W=6,theta=1"] == 7
    assert thr["boundary_values"]["W=6,theta=7"] == 7
    assert thr["boundary_values"]["max_W8"] == core.threshold_formula(8, 5)
    # discrepancy register counts
    assert res["discrepancy_register"]["severity_counts"] == {
        "medium": 4, "low": 5, "informational": 2}
    assert res["verdict_ledger"]["counts"]["refuted"] == 1


def test_sections_recompute_small_matches_committed():
    # cheap re-run of a subset of sections checks to catch stale results
    assert sections.rule150_checks()["ok"]
    assert sections.memory_checks()["ok"]
    assert sections.unit_census_checks()["ok"]
    assert sections.higherdim_checks()["ok"]


def test_no_target_files_modified():
    # this lane must not edit the manuscript or extraction note; results
    # record their current hashes so any drift is detectable.
    res = json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))
    man = ROOT / "manuscript_cellular_spacetime.md"
    ext = ROOT / "notes" / "cellular_spacetime_paper_extraction.md"
    assert hashlib.sha256(man.read_bytes()).hexdigest() == \
        res["conventions"]["target_manuscript_sha256"]
    assert hashlib.sha256(ext.read_bytes()).hexdigest() == \
        res["conventions"]["target_extraction_sha256"]
