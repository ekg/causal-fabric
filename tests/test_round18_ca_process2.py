"""Tests for the Round-18 lane `round18_ca_process2` (prefix R18CP2-).

Exact arithmetic assertions only: schema, manifest, determinism, no-float and
no-sibling/no-random/no-clock imports, declared model P2, all-n theorems,
bounded certificates, degeneracies, obstruction register and provenance.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from math import gcd
from pathlib import Path

import pytest

from experiments.round18_ca_process2 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_ca_process2"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round18_ca_process2.py"

ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported",
                  "conjectural", "refuted"}
CLAIM_COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]
PREFIX = "R18CP2-"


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
    allowed_lane = "experiments.round18_ca_process2"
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


def test_source_has_no_float_literals_in_core_or_results():
    def walk(node, where):
        assert not isinstance(node, float), f"float value at {where}"
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{where}.{k}")
        elif isinstance(node, (list, tuple)):
            for i, v in enumerate(node):
                walk(v, f"{where}[{i}]")

    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                raise AssertionError(f"float literal in {path.name}")
            if isinstance(node, ast.Constant) and isinstance(node.value, complex):
                raise AssertionError(f"complex literal in {path.name}")
    walk(json.loads(RESULTS_PATH.read_text(encoding="utf-8")), "results")


def test_results_are_canonical_deterministic_json():
    raw = RESULTS_PATH.read_text(encoding="utf-8")
    obj = json.loads(raw)
    canonical = json.dumps(obj, sort_keys=True, indent=2) + "\n"
    assert raw == canonical


def test_manifest_hashes_and_counts(results):
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round18_ca_process2"
    assert manifest["owner"] == "round18-ca-process2"
    assert manifest["round"] == 18
    assert manifest["prefix"] == PREFIX
    assert manifest["command"] == "python3 -m experiments.round18_ca_process2.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round18_ca_process2.py"
    raw = RESULTS_PATH.read_bytes()
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    assert manifest["results_bytes"] == len(raw)
    assert manifest["all_checks_passed"] is True
    assert manifest["check_count"] == 16
    assert manifest["checks_passed"] == 16
    assert manifest["claim_count"] == 11
    assert manifest["theorem_index"] == [f"{PREFIX}{i:02d}" for i in range(1, 12)]
    src = manifest["source_sha256"]
    for rel in (
        "experiments/round18_ca_process2/__init__.py",
        "experiments/round18_ca_process2/core.py",
        "experiments/round18_ca_process2/sections.py",
        "experiments/round18_ca_process2/run_all.py",
        "experiments/round18_ca_process2/notes.md",
        "experiments/round18_ca_process2/claims.tsv",
        "tests/test_round18_ca_process2.py",
    ):
        assert rel in src
        assert src[rel] == _sha256(ROOT / rel), rel
    assert manifest["caps"] == sections.CAPS


def test_claims_tsv_schema_and_theorem_coverage():
    rows = list(csv.DictReader(CLAIMS_PATH.open(encoding="utf-8", newline=""), delimiter="\t"))
    assert len(rows) == 11
    assert list(rows[0].keys()) == CLAIM_COLUMNS
    assert [r["id"] for r in rows] == [f"{PREFIX}{i:02d}" for i in range(1, 12)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round18-ca-process2"
        assert r["round"] == "18"
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip()
        assert len(r["claim"]) > 100


def test_summary_all_checks_pass(results):
    s = results["summary"]
    assert s["check_count"] == 16
    assert len(s["checks"]) == 16
    assert s["checks_passed"] == 16
    assert s["all_checks_passed"] is True
    assert all(c["ok"] for c in s["checks"])
    names = [c["name"] for c in s["checks"]]
    assert names[0] == "C01_declarations_hygiene_and_sources"
    assert names[-1] == "C16_no_float_and_deterministic_serialisation"


# ---------------------------------------------------------------------------
# Declared model and core exact arithmetic
# ---------------------------------------------------------------------------


def test_declared_conventions_and_exact_flags(results):
    conv = results["conventions"]
    flags = conv["exact_arithmetic_flags"]
    assert flags["floats_used"] is False
    assert flags["randomness_used"] is False
    assert flags["wall_clock_used"] is False
    assert flags["third_party_library_used"] is False
    assert flags["sibling_lane_import_used"] is False
    assert flags["extended_euclid_inverses"] is True
    assert flags["gf2_gaussian_elimination"] is True
    assert conv["startup_web_activity"]["web_search_response_ids"] == ["my0z3k3ak7vvrb"]
    assert conv["startup_web_activity"]["fetch_content_response_ids"] == [
        "my0z3qmqvhrxik", "my0z3ntvkjz6r6", "my0z3ycj7tvfuj", "my0z3xfm5ymzjx",
    ]
    defs = conv["definitions"]
    for key in ("ring", "sigma_m", "tau", "rho_circ", "signed_window",
                "span_circ", "q_min", "family_ball", "family_inverse",
                "identity_tau0", "n4_degeneracy", "class_D"):
        assert key in defs
    assert "0" in defs["identity_tau0"] and "Omega^circ" in defs["identity_tau0"]


def test_core_polynomial_and_sigma_exactness():
    # ring arithmetic and inverse on small exact examples
    n = 7
    B = core.ball_mask(1, n)
    Q = core.dk_mask(3, 2, n)
    assert core.ring_mul(B, Q, n) == 1
    assert core.ring_inv(B, n) == Q
    assert core.ring_pow(B, 1, n) == B
    assert core.sigma_mask(B, 2, n) == core.ring_pow(B, 2, n)
    # ring automorphism commutes with rev/inv and tau
    for p in range(1, 1 << 5):
        if core.ring_inv(p, 5) is None:
            continue
        for m in core.units_mod_n(5):
            sp = core.sigma_mask(p, m, 5)
            assert core.rev_mask(sp, 5) == core.sigma_mask(core.rev_mask(p, 5), m, 5)
            assert core.tau_mask(sp, 5) == core.sigma_mask(core.tau_mask(p, 5), m, 5)
    # extended-Euclid inverse equals exact GF(2) linear solve? at least verify product
    for n in range(2, 8):
        for p in range(1, 1 << n):
            q = core.ring_inv(p, n)
            if q is not None:
                assert core.ring_mul(p, q, n) == 1


def test_family_theorem_exact_assertions(results):
    fam = results["family_certificate"]
    assert fam["rows_checked"] == 156
    assert fam["failures"] == 0
    by_key = {(r["h"], r["k"], r["r"], r["extension_rule150"]): r for r in fam["rows"]}
    for r in fam["rows"]:
        assert r["ok"] is True
        h, k, n = r["h"], r["k"], r["n"]
        d = 2 * h + 1
        assert r["d"] == d
        assert r["support_B"] == 2 * h + 1
        assert r["support_Q"] == 2 * k + 1
        assert r["rho_std_B"] == h
        assert r["rho_std_Q"] == (n - h) // 2
        assert r["rho_circ_B"] == h
        assert r["rho_circ_Q"] == k
        assert r["span_circ_B"] == 2 * h
        assert r["span_circ_Q"] == 2 * k
        assert r["q_min_B"] == 1 << (2 * h)
        assert r["q_min_Q"] == 1 << (2 * ((n - h) // 2))
        assert r["q_circ_B"] == 1 << (2 * h)
        assert r["q_circ_Q"] == 1 << (2 * k)
        assert r["omega_circ_B"] == n * (2 * h + 1)
        assert r["omega_circ_Q"] == n * (2 * k + 1)
        assert r["distinct_pair"] == (not (h == 1 and k == 1 and n == 4))
    # h=1 Rule-150 reproduction
    r7 = by_key[(1, 2, 1, False)]
    assert (r7["rho_circ_B"], r7["rho_circ_Q"]) == (1, 2)
    assert (r7["q_circ_B"], r7["q_circ_Q"]) == (4, 16)
    # extension row n=100? k=33,r=1 -> n=100
    ext = [r for r in fam["rows"] if r["extension_rule150"]]
    assert len(ext) == 36
    assert max(r["k"] for r in ext) == 30


def test_unit_criterion_assertions(results):
    uc = results["unit_criterion_certificate"]
    assert uc["rows_checked"] == 236
    assert uc["failures"] == 0
    for r in uc["rows"]:
        assert r["ok"] is True
        assert r["expected_unit"] == (r["gcd_d_n"] == 1)
        assert r["is_unit"] == r["expected_unit"]


def test_duality_spectrum_assertions(results):
    dual = results["duality_spectrum_certificate"]
    assert dual["pairs_checked"] == 6
    assert dual["total_canonical_cuts"] == 82554
    assert dual["total_mismatches"] == 0
    for r in dual["rows"]:
        assert r["n"] in (4, 5, 7, 8)
        assert r["mismatches"] == 0
        n = r["n"]
        assert r["canonical_cuts"] == (1 << (2 * n - 1)) - 1
        assert 0 <= r["max_lambda"] <= n
    assert {r["n"] for r in dual["rows"]} == {4, 5, 7, 8}


def test_shared_layout_assertions(results):
    sh = results["shared_layout_certificate"]
    assert sh["rows_checked"] == 30
    assert sh["failures"] == 0
    assert sh["max_shared_min_gap"] == 3
    for r in sh["rows"]:
        assert r["ok"] is True
        assert r["shared_min_gap"] <= r["shared_gap_at_m0"]
        if r["h"] == 1:
            expected = 0 if r["r"] == 1 else 1
            assert r["shared_min_gap"] == expected
    w = [r for r in sh["rows"] if r["h"] == 2 and r["k"] == 2 and r["r"] == 2][0]
    assert w["n"] == 12 and w["shared_min_gap"] == 3


def test_layout_invariance_assertions(results):
    li = results["layout_invariance_certificate"]
    assert li["rows_checked"] == 36
    assert li["failures"] == 0
    for r in li["rows"]:
        assert r["ok"] is True
        assert r["rho_orbit_sorted"] == sorted(r["rho_orbit_sorted"])
        assert r["rho_circ"] in r["rho_orbit_sorted"]


def test_repeated_execution_assertions(results):
    re = results["repeated_execution_certificate"]
    assert re["fixed_layout_power_failures"] == 0
    assert re["frobenius_failures"] == 0
    assert re["q_power_failures"] == 0
    assert re["fixed_layout_power_rows"] > 200
    assert re["frobenius_rows"] > 100
    assert re["q_power_rows"] == 72
    for r in re["q_power_table"]:
        assert r["ok"] is True and r["tau(B^m)_equals_Q^m"] is True
    # fixed-layout law sample and direct recomputation: h=1,k=4,r=1 -> n=13, m=3 -> rho=3
    for r in re["fixed_layout_power_sample"]:
        assert r["rho_B_power_m"] == r["expected"] == r["m"] * r["h"]
    n13 = 3 * 4 + 1
    B13 = core.ball_mask(1, n13)
    assert core.circular_radius(core.ring_pow(B13, 3, n13), n13) == 3


def test_composition_assertions(results):
    comp = results["composition_certificate"]
    assert comp["failures"] == 0
    assert comp["rows_checked"] == 39
    w7 = comp["non_subadditivity_rho_circ_n7"]
    assert w7["ok"] is True
    assert (w7["rho_circ_a"], w7["rho_circ_b"], w7["rho_circ_ab"]) == (1, 1, 3)
    w8 = comp["non_subadditivity_span_circ_n8"]
    assert w8["ok"] is True
    assert (w8["span_circ_a"], w8["span_circ_b"], w8["span_circ_ab"]) == (2, 2, 7)


def test_streaming_and_bridge_assertions(results):
    fam = results["family_certificate"]
    for r in fam["rows"]:
        h, k, n = r["h"], r["k"], r["n"]
        assert r["q_min_B"] == 1 << (2 * h)
        assert r["q_circ_Q"] == 1 << (2 * k)
        assert r["span_circ_B"] == 2 * h
        assert r["span_circ_Q"] == 2 * k
    br = results["bridge_certificate"]
    assert br["failures"] == 0
    assert len(br["rows"]) == 12
    for r in br["rows"]:
        assert r["ok"] is True and r["dep"] == r["rho"]
        assert r["dependency_set"] == core.support_list(
            core.ball_mask(r["h"], r["n"]) if r["member"] == "B"
            else core.dk_mask(2 * r["h"] + 1, r["k"], r["n"]), r["n"])
    for r in br["nonlinear_rule_examples"]:
        assert r["ok"] is True and r["dep"] == 1
        assert sorted(r["dependency_set"]) == sorted([0, 1, r["n"] - 1])


def test_radius_one_assertions(results):
    ro = results["radius_one_certificate"]
    assert ro["rows_checked"] == 38
    assert ro["failures"] == 0
    for r in ro["rows"]:
        assert r["ok"] is True
        n = r["n"]
        shifts = sorted({1, 1 << 1, 1 << (n - 1)})
        expected = sorted(set(shifts) | ({core.ball_mask(1, n)} if gcd(3, n) == 1 else set()))
        assert r["expected_masks"] == expected
        assert r["unit_radius_one_masks"] == expected


def test_unit_census_and_negative_findings(results):
    uc = results["unit_inverse_census"]
    assert uc["n_max"] == 12
    assert uc["totals"]["units"] == 3457
    assert uc["totals"]["fixed_units"] == 361
    assert uc["totals"]["distinct_pairs"] == 1548
    assert uc["totals"]["inverse_product_failures"] == 0
    assert uc["totals"]["tau_involution_failures"] == 0
    rows = {r["n"]: r for r in uc["rows"]}
    assert rows[4]["fixed_by_tau"] == 8 and rows[4]["distinct_pairs"] == 0
    assert rows[5]["distinct_pairs"] == 5
    assert rows[7]["distinct_pairs"] == 21
    neg = results["negative_findings"]
    assert neg["total_failures"] == 0
    assert neg["support_product_rows"]
    for r in neg["support_product_rows"]:
        assert r["ok"] is True and r["below_n"] is True
        assert r["support_p"] == 3 and r["support_q"] == 3
        assert r["product"] == 9 < r["n"]
    ns = {(r["n"], r["p"], r["q"]) for r in neg["support_product_rows"]}
    assert (10, 21, 276) in ns
    assert (12, 67, 3088) in ns
    assert neg["distinct_nonfixed_layout_tie_rows"]
    for r in neg["distinct_nonfixed_layout_tie_rows"]:
        assert r["ok"] is True
        assert r["p"] != r["tau_p"]
        assert r["support"] == 3


def test_degeneracies_and_ties_assertions(results):
    dg = results["degeneracy_certificate"]
    assert dg["failures"] == 0
    ident = dg["identity"]
    assert ident["ok"] is True
    assert ident["rho"] == 0 and ident["rho_circ"] == 0
    assert ident["support"] == 1 and ident["streaming_states"] == 1
    assert all(v == 0 for v in ident["tau0_costs"].values())
    n4 = dg["n4"]
    assert n4["ok"] is True and n4["equal"] is True and n4["self_inverse"] is True
    assert len(dg["diagonal_tie_rows"]) == 10
    for r in dg["diagonal_tie_rows"]:
        assert r["ok"] is True
        assert r["rho_circ_B"] == r["rho_circ_Q"] == r["h"]
        assert r["span_circ_B"] == r["span_circ_Q"] == 2 * r["h"]
        assert r["support_B"] == r["support_Q"] == 2 * r["h"] + 1
        assert r["distinct_pair"] == r["expected_distinct"]
    # fixed-layout rho can differ on a layout tie
    t = [r for r in dg["diagonal_tie_rows"] if r["h"] == 2 and r["n"] == 12][0]
    assert t["rho_std_B"] == 2 and t["rho_std_Q"] == 5
    assert len(dg["sign_reversal_rows"]) == 4
    for r in dg["sign_reversal_rows"]:
        assert r["ok"] is True and r["rho_circ_B"] == r["h"] > r["rho_circ_Q"] == 1


def test_obstruction_register_and_nonclaims(results):
    reg = results["obstruction_register"]["register"]
    assert [r["id"] for r in reg] == [f"O{k}" for k in range(1, 12)]
    kinds = {r["id"]: r["kind"] for r in reg}
    assert "bridge" in kinds["O1"]
    assert "no-go" in kinds["O2"] and "no-go" in kinds["O3"]
    assert "negative" in kinds["O4"]
    assert "tie" in kinds["O5"] and "gap" in kinds["O6"]
    assert "caps" in kinds["O8"] and "non-claim" in kinds["O9"]
    assert len(results["obstruction_register"]["open_questions"]) >= 5
    th = results["theorem_statements"]
    assert sorted(th.keys()) == [f"{PREFIX}{i:02d}" for i in range(1, 12)]
    for k, v in th.items():
        assert "statement" in v and len(v["statement"]) > 80


def test_spectral_blindness_table_and_provenance(results):
    sp = results["spectral_blindness_table"]
    assert sp["rows_checked"] > 0
    for r in sp["rows"]:
        assert r["delta_A_circ"] == r["k"] - r["h"] > 0
        assert r["delta_support"] == 2 * (r["k"] - r["h"])
        assert r["delta_q_circ"] == (1 << (2 * r["k"])) - (1 << (2 * r["h"]))
        half = r["estimator_error_lower_bound_at_least_half_delta"]
        assert half["numerator"] == r["k"] - r["h"]
        assert half["denominator"] == 2
        assert half["ceil_integer"] == (r["k"] - r["h"] + 1) // 2
    srcs = {s["key"]: s for s in results["sources"]}
    assert srcs["HSMR2019"]["doi"] == "10.1016/j.amc.2019.03.060"
    assert srcs["HSMR2019"]["response_id"] == "my0z3qmqvhrxik"
    assert "Theorem 1" in srcs["HSMR2019"]["used"]
    assert "Proposition 1" in srcs["HSMR2019"]["used"]
    assert srcs["DELREY2013"]["response_id"] == "my0z3ycj7tvfuj"
    assert srcs["MDPI2019R3"]["response_id"] == "my0z3ntvkjz6r6"
    assert "null boundary" in srcs["MDPI2019R3"]["caveat"].lower()
    assert srcs["BORELLO_WILLEMS"]["response_id"] == "my0z3xfm5ymzjx"
    for s in results["sources"]:
        assert s.get("url") and s.get("response_id")
        assert s.get("caveat") and s["caveat"].strip()
        assert len(s["quotes"]) >= 1
        for q in s["quotes"]:
            assert len(q["quote_sha256"]) == 64
            assert q["quote_sha256"] == hashlib.sha256(
                q["text"].encode("utf-8")).hexdigest()
    prov = results["provenance_sha256"]
    for rel in (
        "ROUND18_BRIEF.md",
        "experiments/round18_ca_general/notes.md",
        "experiments/round18_ca_spacetime/notes.md",
        "experiments/round18_ca_nonlinear/notes.md",
        "experiments/round18_ca_bridge/notes.md",
        "experiments/round18_heterodox3/notes.md",
        "experiments/round18_heterodox4/notes.md",
    ):
        assert rel in prov
        assert prov[rel] == _sha256(ROOT / rel)
