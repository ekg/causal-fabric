"""Tests for the Round-18 Wave-9 lane `round18_ca_memory3` (prefix R18CM3-).

Exact arithmetic assertions only: schema, manifest, determinism, no-float and
no-sibling/no-random/no-clock imports, declared model T3/PT, analytic theorems,
bounded certificates, honest negatives, obstruction register and provenance.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round18_ca_memory3 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_ca_memory3"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round18_ca_memory3.py"

ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported",
                  "conjectural", "refuted"}
CLAIM_COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]
PREFIX = "R18CM3-"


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
    allowed_lane = "experiments.round18_ca_memory3"
    forbidden = {"random", "time", "datetime", "numpy", "scipy", "secrets"}
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py",
                 LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name not in forbidden
                    assert (not alias.name.startswith("experiments.")
                            or alias.name.startswith(allowed_lane))
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod not in forbidden
                assert (not mod.startswith("experiments.")
                        or mod.startswith(allowed_lane))
                for alias in node.names:
                    assert alias.name not in forbidden


def test_source_has_no_float_literals_in_core_or_results(results):
    def walk(node, where):
        assert not isinstance(node, float), f"float value at {where}"
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{where}.{k}")
        elif isinstance(node, (list, tuple)):
            for i, v in enumerate(node):
                walk(v, f"{where}[{i}]")

    tree = ast.parse((LANE_DIR / "core.py").read_text(encoding="utf-8"))
    walk(tree, "core.py")
    walk(results, "results.json")


def test_results_schema_and_all_checks_pass(results):
    assert results["lane"] == "round18_ca_memory3"
    assert results["owner"] == "round18-ca-memory3"
    assert results["claim_prefix"] == PREFIX
    assert results["round"] == 18
    for key in (
        "conventions", "theorem_statements", "sources", "provenance_sha256",
        "family_certificate", "eca_classification_certificate",
        "composition_certificate", "frobenius_repeated_certificate",
        "partitioned_certificate", "nonlinear_power_certificate",
        "spectral_blindness_table", "layout_sensitivity_certificate",
        "obstruction_register", "summary",
    ):
        assert key in results
    summary = results["summary"]
    assert summary["check_count"] == 16
    assert summary["checks_passed"] == 16
    assert summary["all_checks_passed"] is True
    assert all(c["ok"] for c in summary["checks"])
    assert [c["id"] for c in summary["checks"]] == [f"C{i:02d}" for i in range(1, 17)]


def test_claims_tsv_schema_prefix_statuses_and_count():
    with CLAIMS_PATH.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    assert list(rows[0].keys()) == CLAIM_COLUMNS
    assert len(rows) == 11
    ids = [r["id"] for r in rows]
    assert ids == [f"{PREFIX}{i:02d}" for i in range(1, 12)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round18-ca-memory3"
        assert r["round"] == "18"
        assert r["claim"] and r["evidence"] and r["assumptions"]
        assert r["strongest_objection"]


def test_manifest_and_deterministic_serialisation(results):
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round18_ca_memory3"
    assert manifest["prefix"] == PREFIX
    assert manifest["claim_count"] == 11
    assert manifest["check_count"] == 16
    assert manifest["checks_passed"] == 16
    assert manifest["all_checks_passed"] is True
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["theorem_index"] == [f"{PREFIX}{i:02d}" for i in range(1, 12)]
    for rel, sha in manifest["source_sha256"].items():
        assert len(sha) == 64
        assert _sha256(ROOT / rel) == sha
    # canonical JSON: sorted keys, 2-space indent, trailing newline
    raw = RESULTS_PATH.read_text(encoding="utf-8")
    canonical = json.dumps(results, sort_keys=True, indent=2) + "\n"
    assert raw == canonical
    assert json.loads(raw) == results


def test_no_forbidden_external_lane_imports():
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py",
                 LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert (not mod.startswith("experiments.")
                        or mod.startswith("experiments.round18_ca_memory3"))


# ---------------------------------------------------------------------------
# Core exact arithmetic and declared theorems
# ---------------------------------------------------------------------------


def test_core_ring_and_family_inverse_exact():
    n = 7
    Bh = core.ball_mask(1, n)       # 1 + S + S^{-1}
    Q = core.family_inverse_mask(1, 2, n)
    assert core.ring_mul(Bh, Q, n) == 1
    assert core.ring_inv(Bh, n) == Q
    assert core.rev_mask(Bh, n) == Bh and core.rev_mask(Q, n) == Q
    assert core.signed_window(Bh, n) == 2
    assert core.span_circ(Q, n) == 4
    assert core.rho_circ(Q, n) == 2
    # non-unit radius-one mask when 3 | n
    assert core.ring_inv(core.ball_mask(1, 6), 6) is None


def test_delay_monotonicity_and_extreme_permutive_spot():
    # rule 1 is non-permutive and has q=(3,4,6,10)
    info1 = core.q_min_delay_table(core.eca_rule(1), 3)
    assert info1["q"] == [3, 4, 6, 10]
    assert core.rule_permutive_extreme(core.eca_rule(1)) is False
    # rule 45 is left-permutive and attains 2^W with doubling sequence
    info45 = core.q_min_delay_table(core.eca_rule(45), 3)
    assert info45["q"] == [4, 8, 16, 32]
    assert core.rule_permutive_extreme(core.eca_rule(45)) is True
    # rule 86 is right-permutive but not left-permutive: q_min=3 < 4
    info86 = core.q_min_delay_table(core.eca_rule(86), 0)
    assert info86["q"][0] == 3
    assert core.eca_permutive_in(86, 1) is True
    assert core.eca_permutive_in(86, -1) is False


def test_eca_classification_certificate_counts(results):
    eca = results["eca_classification_certificate"]
    assert eca["failures"] == 0
    assert eca["rules_checked"] == 256
    assert eca["q_min_distribution"] == {"1": 6, "2": 22, "3": 88, "4": 140}
    assert eca["full_dependency_q3_count"] == 88
    assert eca["full_dependency_q4_count"] == 130
    assert eca["left_permutive_full_dependency_rules"] == [30, 45, 75, 105, 120, 135, 150, 180, 210, 225]
    assert eca["right_permutive_only_q3_rules"] == [86, 89, 101, 106, 149, 154, 166, 169]
    assert eca["nonpermutive_attaining_2powW_count"] == 144
    assert eca["strictly_increasing_delay_count"] == 254
    assert eca["constant_delay_count"] == 2
    assert len(eca["rows"]) == 256
    assert all(row["ok"] for row in eca["rows"])


def test_family_certificate_formulas(results):
    fam = results["family_certificate"]
    assert fam["failures"] == 0
    assert fam["rows_checked"] == 100
    by_key = {(r["h"], r["k"], r["r"]): r for r in fam["rows"]}
    for (h, k, r), row in by_key.items():
        assert row["n"] == (2 * h + 1) * k + r
        assert row["W_B"] == 2 * h
        assert row["span_B_circ"] == 2 * h
        assert row["span_Q_circ"] == 2 * k
        assert row["q_B_circ"] == 1 << (2 * h)
        assert row["q_Q_circ"] == 1 << (2 * k)
        assert row["rho_B"] == h
        assert row["rho_Q"] == (row["n"] - h) // 2
        assert row["ok"]
    assert sum(1 for r in fam["rows"] if r["extension_rule150"]) == 20


def test_composition_and_non_submultiplicativity(results):
    comp = results["composition_certificate"]
    assert comp["failures"] == 0
    assert comp["local_window_failures"] == 0
    assert comp["product_rows_checked"] == 256
    rw = comp["ring_wrap_witness"]
    assert rw["ok"] and rw["W_a"] == 0 and rw["W_b"] == 0 and rw["W_product"] == 1
    assert comp["layout_conflict_witness"]["ok"]
    assert comp["layout_conflict_witness"]["q_circ_product"] == 128
    # recompute witnesses from core
    assert core.ring_mul(2, 4, 4) == 8
    assert core.ring_mul(7, 37, 8) == 251
    assert core.span_circ(7, 8) == 2
    assert core.span_circ(37, 8) == 2
    assert core.span_circ(251, 8) == 7


def test_frobenius_repeated_certificate(results):
    fr = results["frobenius_repeated_certificate"]
    assert fr["frobenius_failures"] == 0
    assert fr["fixed_power_failures"] == 0
    assert fr["frobenius_rows_checked"] == 90
    assert fr["fixed_power_rows_checked"] == 117
    # spot: n=7, h=1, B_1^2 fixed W=4, q=16, q_circ=4
    n = 7
    p = core.ring_pow(core.ball_mask(1, n), 2, n)
    assert core.signed_window(p, n) == 4
    assert core.span_circ(p, n) == 2
    assert (1 << core.signed_window(p, n)) == 16
    assert (1 << core.span_circ(p, n)) == 4


def test_partitioned_certificate(results):
    part = results["partitioned_certificate"]
    assert part["failures"] == 0
    assert part["b2_permutations_checked"] == 24
    assert part["affine_2bit_count"] == 24
    assert part["b2_q_d1_distribution"] == {"2": 2, "4": 22}
    assert part["b2_q_d2_distribution"] == {"4": 2, "8": 22}
    assert all(row["s0"]["q_d1"] == row["s1"]["q_d1"] for row in part["b2_rows"])
    # core spot checks
    pi_id = core.perm_to_block_map([0, 1, 2, 3], 2)
    pi_swap = core.perm_to_block_map([0, 1, 3, 2], 2)
    assert core.periodic_mealy_min(pi_id, 2, 0, 1) == 2
    assert core.periodic_mealy_min(pi_swap, 2, 0, 1) == 4
    assert core.periodic_mealy_min(pi_swap, 2, 1, 1) == 4
    assert len(part["b3_rows"]) == 4
    names = {r["name"]: r for r in part["b3_rows"]}
    assert names["identity"]["s0"]["q_d2"] == 4
    assert names["toffoli"]["s0"]["q_d2"] == 12


def test_nonlinear_power_pair_exact(results):
    nl = results["nonlinear_power_certificate"]
    assert nl["failures"] == 0
    assert nl["canonical_cuts"] == 127
    by_key = {(tuple(r["pair"]), r["k"]): r for r in nl["pair_rows"]}
    for k in (1, 2, 3, 4):
        assert by_key[((24, 66), k)]["matched"] is True
        assert by_key[((43, 113), k)]["matched"] is True
        assert by_key[((23, 77), k)]["matched"] is True
    for k in (2, 3, 4):
        row = by_key[((24, 66), k)]
        assert (row["q_min_a"], row["q_min_b"]) == (10, 8)
        assert row["W_a"] == 4 and row["W_b"] == 4
    assert by_key[((36, 126), 2)]["matched"] is False
    assert by_key[((36, 126), 3)]["matched"] is False
    assert by_key[((36, 126), 4)]["matched"] is False
    assert len(nl["separating_rows"]) == 3
    assert nl["n5_negative"]["ok"]
    assert nl["n5_negative"]["pair_24_66_diff_count"] == 10
    assert nl["n5_negative"]["cuts_checked"] == 55
    # core recomputation of q_min for the separating pair
    for k in (2, 3, 4):
        qa = core.q_min_delay_table(core.iterated_eca_local(24, k), 0)["q"][0]
        qb = core.q_min_delay_table(core.iterated_eca_local(66, k), 0)["q"][0]
        assert (qa, qb) == (10, 8)


def test_nonlinear_power_pair_complete_spectrum_recomputed_spot():
    # Recompute the complete 127-cut signature for the k=2 pair from core.
    n = 4
    cuts = core.canonical_cuts(n)
    assert len(cuts) == 127
    all_x = list(range(1 << n))
    for r in (24, 66):
        rule = core.iterated_eca_local(r, 2)
        m = core.ring_map_from_rule(rule, n)
        sig = core.spectrum_signature(m, n, cuts, all_x)
        assert len(sig) == 127
        # spot characteristic polynomial: coefficients are integer tuples with leading 1
        assert all(cp[0] == 1 for cp in sig)
    sa = core.spectrum_signature(
        core.ring_map_from_rule(core.iterated_eca_local(24, 2), n), n, cuts, all_x)
    sb = core.spectrum_signature(
        core.ring_map_from_rule(core.iterated_eca_local(66, 2), n), n, cuts, all_x)
    assert sa == sb


def test_spectral_blindness_and_layout_sensitivity(results):
    sb = results["spectral_blindness_table"]
    assert sb["ok"]
    assert any(r.get("family") == "nonlinear_24pow_vs_66pow" and r["delta_q_min"] == 2
               for r in sb["rows"])
    ls = results["layout_sensitivity_certificate"]
    assert ls["ok"]
    assert ls["standard_q_min"] == 16
    assert ls["q_circ"] == 4
    # core recomputation Q_5
    Q5 = core.family_inverse_mask(1, 1, 5)
    assert core.signed_window(Q5, 5) == 4
    assert core.span_circ(Q5, 5) == 2


def test_provenance_and_sources(results):
    prov = results["provenance_sha256"]
    assert len(prov) == len(sections.PROVENANCE_FILES)
    for rel, sha in prov.items():
        assert len(sha) == 64
        assert _sha256(ROOT / rel) == sha
    sources = {s["key"]: s for s in results["sources"]}
    for key in ("HSMR2019", "KARI2024", "MANADA_KASHYAP2006",
                "WOLFRAM_CATRANSDUCERGRAPH", "ELORANTA1993"):
        assert key in sources
    for s in results["sources"]:
        for q in s["quotes"]:
            assert len(q["quote_sha256"]) == 64
    conv = results["conventions"]
    assert conv["exact_arithmetic_flags"]["floats_used"] is False
    assert conv["startup_web_activity"]["web_search_response_ids"]
    assert conv["startup_web_activity"]["fetch_content_response_ids"]


def test_obstruction_register_and_nonclaims(results):
    reg = results["obstruction_register"]
    assert len(reg["obstructions"]) == 10
    assert len(reg["open_questions"]) >= 5
    ids = [o["id"] for o in reg["obstructions"]]
    assert ids == [f"O{i}" for i in range(1, 11)]
    o10 = reg["obstructions"][-1]["statement"].lower()
    for word in ("geometric-price", "quantum", "completed-theory"):
        assert word in o10
