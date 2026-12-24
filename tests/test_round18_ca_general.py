"""Tests for the Round-18 lane `round18_ca_general` (prefix R18CAG-).

Exact arithmetic assertions only; no float certificates.  Checks schema,
manifest, determinism, no-sibling/no-random/no-clock imports, declared model,
the all-n theorems, exact bounded certificates, degeneracies, no-go register
and provenance.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round18_ca_general import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_ca_general"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round18_ca_general.py"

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


# ---------------------------------------------------------------------------
# Structural / provenance / schema
# ---------------------------------------------------------------------------


def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round18_ca_general"
    forbidden = {"random", "time", "datetime", "numpy", "scipy", "secrets"}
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
                assert mod not in forbidden, f"forbidden import {mod} in {path.name}"
                assert (not mod.startswith("experiments.")
                        or mod.startswith(allowed_lane)), (
                    f"sibling from-import {mod} in {path.name}")
                for alias in node.names:
                    assert alias.name not in forbidden


def test_source_has_no_float_literals_in_core_or_results():
    def walk(node, where):
        assert not isinstance(node, float), f"float value at {where}"
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{where}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{where}[{i}]")

    walk(json.loads(RESULTS_PATH.read_text(encoding="utf-8")), "results")
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py",
                 LANE_DIR / "run_all.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, float), (
                    f"float literal in {path.name}")
                assert not isinstance(node.value, complex), (
                    f"complex literal in {path.name}")


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round18_ca_general"
    assert manifest["owner"] == "round18-ca-general"
    assert manifest["round"] == 18
    assert manifest["prefix"] == "R18CAG-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round18_ca_general.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round18_ca_general.py"
    assert manifest["all_checks_passed"] is True
    assert manifest["claim_count"] == 12
    assert manifest["check_count"] == 16
    assert manifest["checks_passed"] == 16
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
    for required in (
        "tests/test_round18_ca_general.py",
        "experiments/round18_ca_general/core.py",
        "experiments/round18_ca_general/sections.py",
        "experiments/round18_ca_general/run_all.py",
        "experiments/round18_ca_general/notes.md",
        "experiments/round18_ca_general/claims.tsv",
        "experiments/round18_ca_general/__init__.py",
    ):
        assert required in manifest["source_sha256"]


def test_claims_ledger_schema():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 12
    assert [r["id"] for r in rows] == [f"R18CAG-{k:02d}" for k in range(1, 13)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round18-ca-general"
        assert r["round"] == "18"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["strongest_objection"].strip()


def test_determinism_committed_results_equal_rebuild(results):
    rebuilt = json.dumps(run_all.build_results(), indent=2, sort_keys=True) + "\n"
    assert rebuilt == RESULTS_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Core exact arithmetic sanity
# ---------------------------------------------------------------------------


def test_core_polynomial_inverse_and_galois_rings():
    # Rule 150 n=5: P=1+S+S^4, Q=1+S^2+S^3.
    p5 = core.rule150_polynomial(5)
    q5 = core.inverse_ext_gcd(p5, 5)
    assert p5 == 0b10011 and q5 == 0b01101
    assert core.poly_mul_cyclic(p5, q5, 5) == 1
    assert core.inverse_linear_solve(p5, 5) == q5
    # 1+S is never a unit on a periodic ring (root S=1).
    for n in (3, 5, 6, 7, 9, 10):
        assert core.inverse_ext_gcd(0b11, n) is None
        assert core.is_unit(0b11, n) is False
    # Rule 90 = S + S^{-1} is never a unit; x*(S+S^{-1}) = (1+S)^2.
    for n in (5, 6, 7, 8, 9, 10):
        p90 = core.monomial_shift(1, 1, n) ^ core.monomial_shift(1, n - 1, n)
        assert core.is_unit(p90, n) is False
    # n=2 degeneracy: 1+S+S^{-1} = 1 (the two S terms cancel).
    assert core.rule150_polynomial(2) == 1
    # n=4 self-inverse degeneracy.
    p4 = core.rule150_polynomial(4)
    assert core.inverse_ext_gcd(p4, 4) == p4
    # Unit-count formula factor degrees.
    assert core.factor_degrees_gf2((1 << 9) | 1) == [1, 2, 6]
    assert core.unit_count_formula(9)[0] == 189
    assert core.unit_count_formula(11)[0] == 1023
    # tau involution and decimation commutation on a sample.
    for n in (5, 7, 8):
        for p in (7, 11, 19, 26):
            if core.inverse_ext_gcd(p, n) is None:
                continue
            t = core.tau_map(p, n)
            assert core.tau_map(t, n) == p
            assert core.tau_map(core.decimate(p, 2, n), n) == core.decimate(t, 2, n)


def test_core_layout_radii_and_bridge_identities():
    # n=5, Q_5 support {0,2,3}; decimation by m=2 maps it to ball radius 1.
    q5 = core.inverse_ext_gcd(core.rule150_polynomial(5), 5)
    assert core.support_list(q5, 5) == [0, 2, 3]
    assert core.signed_radius(q5, 5) == 2
    dec = core.decimate(q5, 2, 5)
    assert core.support_list(dec, 5) == [0, 1, 4]
    assert core.signed_radius(dec, 5) == 1
    assert core.layout_circ_radius(q5, 5) == 1
    assert core.layout_span_radius(q5, 5) == 1
    # identity p=1 has 0 in every layout radius
    assert core.signed_radius(1, 7) == 0
    assert core.layout_circ_radius(1, 7) == 0
    assert core.layout_span_radius(1, 7) == 0
    # Rule-150 layout values across small n
    for n, k in ((5, 1), (7, 2), (8, 2), (10, 3), (11, 3), (16, 5)):
        P = core.rule150_polynomial(n)
        Q = core.inverse_ext_gcd(P, n)
        assert core.layout_circ_radius(P, n) == 1
        assert core.layout_circ_radius(Q, n) == k
        assert core.layout_span_radius(Q, n) == k
        assert core.support_size(Q) == 2 * k + 1
        assert core.support_size(Q) // 2 <= core.layout_circ_radius(Q, n)


def test_core_power_frobenius_and_depth_sanity():
    # Fixed-layout power law samples.
    for n, k in ((7, 1), (7, 2), (7, 3), (11, 1), (11, 2), (11, 4)):
        P = core.rule150_polynomial(n)
        assert core.signed_radius(core.power_poly(P, k, n), n) == k
    # Frobenius: p^{2^a} = sigma_{2^a}(p); n=5 P^2 = sigma_2(P).
    P5 = core.rule150_polynomial(5)
    assert core.power_poly(P5, 2, 5) == core.decimate(P5, 2, 5)
    assert core.layout_circ_radius(core.power_poly(P5, 2, 5), 5) == 1
    # Multi-rule radius-one library and reachability no-go spot checks.
    assert core.radius_one_unit_generators(6)["unit_generators"] == [1, 2, 32]
    assert core.radius_one_unit_generators(7)["unit_generators"] == [1, 2, 64, 67]
    b6 = core.bfs_unit_generator_distances(6)
    assert set(b6["dist"].keys()) == {1, 2, 4, 8, 16, 32}
    b7 = core.bfs_unit_generator_distances(7)
    assert b7["dist"][core.rule150_polynomial(7)] == 1
    assert b7["dist"][core.inverse_ext_gcd(core.rule150_polynomial(7), 7)] == 6
    # Layout non-subadditivity exact counterexamples.
    assert core.poly_mul_cyclic(2, 25, 7) == 50
    assert core.layout_circ_radius(2, 7) == 1
    assert core.layout_circ_radius(25, 7) == 1
    assert core.layout_circ_radius(50, 7) == 3
    assert core.poly_mul_cyclic(7, 37, 8) == 251
    assert core.layout_span_radius(7, 8) == 1
    assert core.layout_span_radius(37, 8) == 1
    assert core.layout_span_radius(251, 8) == 3


def test_core_duality_spectrum_spot():
    # n=5 pair (7, 26) is a distinct tau pair; lambda profiles match on all cuts.
    n = 5
    p, q = 7, core.tau_map(7, n)
    assert q == 26 and p != q
    lp = core.lambda_profile_canonical(p, n)
    lq = core.lambda_profile_canonical(q, n)
    assert len(lp) == 511
    assert lp == lq


# ---------------------------------------------------------------------------
# Declared conventions, all-n theorems and certificates
# ---------------------------------------------------------------------------


def test_conventions_and_theorems(results):
    conv = results["conventions"]
    for key in ("G1_lattice", "G2_layers", "G3_boundary", "G4_graph_tensors",
                "G5_costs", "G6_minima", "G7_symmetry", "G8_layout_equivalence"):
        assert key in conv["model_G_gen_axioms"] and conv["model_G_gen_axioms"][key].strip()
    assert conv["fields"]["no_floating_point"] is True
    assert conv["fields"]["no_randomness"] is True
    assert conv["fields"]["no_wall_clock"] is True
    assert conv["fields"]["no_sibling_lane_import"] is True
    assert conv["web_search_startup_response_ids"] == ["my0yc85gzlt1tx", "my0ycbqiul072a"]
    assert conv["fetch_content_response_ids"] == ["my0ych3qdtfs16", "my0ycmcovujbef"]
    th = results["theorems"]
    for tid in [f"R18CAG-{k:02d}" for k in range(1, 13)]:
        assert tid in th and th[tid]["title"] and th[tid]["status"]
    for tid in ("R18CAG-02", "R18CAG-03", "R18CAG-04", "R18CAG-05",
                "R18CAG-06", "R18CAG-07", "R18CAG-08", "R18CAG-09"):
        assert th[tid]["status"] == "proved"


def test_unit_inverse_census_and_formula(results):
    uc = results["unit_inverse_census"]
    assert uc["all_checks_pass"] is True
    assert uc["total_units"] == 13824
    assert uc["total_fixed_units"] == 538
    assert uc["total_distinct_pairs"] == 6643
    assert uc["total_failures"] == 0
    assert uc["zero_pair_small_n"] == [2, 3, 4]
    rows = {r["n"]: r for r in uc["rows"]}
    expected_units = {2: 2, 3: 3, 4: 8, 5: 15, 6: 24, 7: 49, 8: 128,
                      9: 189, 10: 480, 11: 1023, 12: 1536, 13: 4095, 14: 6272}
    expected_fixed = {2: 2, 3: 3, 4: 8, 5: 5, 6: 12, 7: 7, 8: 32, 9: 27,
                      10: 40, 11: 33, 12: 192, 13: 65, 14: 112}
    expected_pairs = {2: 0, 3: 0, 4: 0, 5: 5, 6: 6, 7: 21, 8: 48, 9: 81,
                      10: 220, 11: 495, 12: 672, 13: 2015, 14: 3080}
    for n, r in rows.items():
        assert r["units_enumerated"] == expected_units[n]
        assert r["units_formula"] == expected_units[n]
        assert r["unit_count_formula_ok"] is True
        assert r["fixed_units"] == expected_fixed[n]
        assert r["distinct_pairs"] == expected_pairs[n]
        assert r["inverse_identity_failures"] == 0
        assert r["tau_involution_failures"] == 0
        assert r["tau_decimation_commute_failures"] == 0
        assert 2 * r["distinct_pairs"] + r["fixed_units"] == r["units_enumerated"]


def test_linear_solve_crosscheck(results):
    lin = results["linear_solve_crosscheck"]
    assert lin["all_checks_pass"] is True
    assert lin["total_mismatches"] == 0
    assert lin["total_rank_criterion_failures"] == 0
    rows = {r["n"]: r for r in lin["rows"]}
    assert rows[5]["units_checked"] == 15
    assert rows[12]["units_checked"] == 1536
    assert rows[10]["all_polynomials_rank_checked"] is True
    assert rows[11]["all_polynomials_rank_checked"] is False
    for r in lin["rows"]:
        assert r["mismatches"] == 0


def test_duality_spectrum_certificate(results):
    spec = results["duality_spectrum_certificate"]
    assert spec["all_checks_pass"] is True
    assert spec["total_mismatches"] == 0
    assert spec["total_cuts_checked"] == 186848
    rows = {r["n"]: r for r in spec["rows"]}
    assert rows[5]["cuts_checked"] == 2555
    assert rows[6]["cuts_checked"] == 12282
    assert rows[7]["cuts_checked"] == 172011
    assert rows[5]["distinct_pairs"] == 5
    assert rows[6]["distinct_pairs"] == 6
    assert rows[7]["distinct_pairs"] == 21
    for r in spec["rows"]:
        assert r["all_equal"] is True
        assert r["lambda_mismatches"] == 0


def test_rule150_layout_and_shared_gap_certificates(results):
    r150 = results["rule150_layout_certificate"]
    assert r150["all_checks_pass"] is True
    assert r150["n_checked"] == 38
    assert r150["failures"] == 0
    rows = {r["n"]: r for r in r150["rows"]}
    # n=4 full degeneracy
    assert rows[4]["rho_P"] == rows[4]["rho_Q"] == 1
    assert rows[4]["rho_circ_P"] == rows[4]["rho_circ_Q"] == 1
    assert rows[4]["support_size_P"] == rows[4]["support_size_Q"] == 3
    # n=5,7,11,16,64 exact values
    for n, k in ((5, 1), (7, 2), (11, 3), (16, 5), (32, 10)):
        r = rows[n]
        assert r["rho_P"] == 1
        assert r["rho_Q"] == (n - 1) // 2
        assert r["rho_circ_P"] == 1
        assert r["rho_circ_Q"] == k
        assert r["rho_span_P"] == 1
        assert r["rho_span_Q"] == k
        assert r["support_size_P"] == 3
        assert r["support_size_Q"] == 2 * k + 1
        assert r["expected_shared_min_gap"] == (0 if n % 3 == 1 else 1)
        assert r["shared_min_gap"] == r["expected_shared_min_gap"]
        assert r["gap_at_m0"] == r["expected_shared_min_gap"]
        assert r["shared_max_gap"] == (n - 1) // 2 - 1
    # all rows satisfy the general formulas
    for n, r in rows.items():
        k = (n - 1) // 3
        assert r["k_floor_n_minus_1_over_3"] == k
        assert r["rho_circ_Q"] == k and r["rho_span_Q"] == k
        assert r["support_size_Q"] == 2 * k + 1
        assert r["shared_min_gap"] == (0 if n % 3 == 1 else 1)
        assert r["gap_at_m0"] == r["shared_min_gap"]
        assert r["m0_inverse_of_3_mod_n"] * 3 % n == 1
        assert r["shared_max_gap"] == (n - 1) // 2 - 1


def test_fixed_power_and_frobenius_certificates(results):
    fp = results["fixed_layout_power_certificate"]
    assert fp["all_checks_pass"] is True
    assert fp["total_checks"] == 9834
    assert fp["total_failures"] == 0
    fr = results["frobenius_certificate"]
    assert fr["all_checks_pass"] is True
    assert fr["total_failures"] == 0
    assert fr["total_regime_checks"] == 2611
    assert fr["total_strict_reductions"] == 183
    rows = {r["n"]: r for r in fr["rows"]}
    assert rows[5]["odd_layout_checked"] is True
    assert rows[5]["odd_layout_checks"] == 45
    assert rows[6]["odd_layout_checked"] is False
    assert rows[11]["identity_checks"] == 5115
    # strict reduction witness at n=5 (monomial powers collapse)
    red5 = [r for r in fr["strict_reduction_rows"] if r["n"] == 5][0]
    assert red5["strict_reductions"] > 0
    # Rule-150 power layout table
    pt = results["rule150_power_layout_table"]
    assert pt["all_checks_pass"] is True
    assert pt["row_count"] == 29
    assert pt["failures"] == 0
    assert len(pt["reversed_gap_examples"]) == 6
    prot = {(r["n"], r["k"]): r for r in pt["rows"]}
    assert prot[(13, 1)]["rho_circ_Q_power"] == 4
    assert prot[(13, 1)]["frobenius_power_check"] is True
    assert prot[(13, 4)]["rho_circ_P_power"] == 1
    assert prot[(13, 5)]["layout_gap_reversed"] is True
    assert prot[(13, 5)]["rho_circ_Q_power"] == 1
    for r in pt["rows"]:
        assert r["rho_P_power"] == r["k"]
        assert r["rho_P_equals_k"] is True


def test_multi_rule_depth_and_layout_depth(results):
    md = results["multi_rule_depth_certificate"]
    assert md["all_checks_pass"] is True
    assert md["total_failures"] == 0
    assert md["total_mixed_reachability_pairs"] == 0
    rows = {r["n"]: r for r in md["rows"]}
    assert rows[6]["three_divides_n"] is True
    assert rows[6]["reachable_units"] == 6
    assert rows[6]["nonmonomial_reachable_units"] == 0
    assert rows[9]["reachable_units"] == 9
    assert rows[12]["reachable_units"] == 12
    assert rows[5]["reachable_units"] == 15
    assert rows[11]["reachable_units"] == 341
    assert rows[11]["max_finite_D1_gap"] == 29
    assert rows[11]["witness_max_finite_gap"]["p"] == 7
    assert rows[11]["witness_max_finite_gap"]["q"] == 1754
    for r in md["rows"]:
        assert r["pairs_mixed_reachability"] == 0
        assert r["n"] in (2, 3, 4) or r["unit_generators"] is not None
    ld = results["rule150_layout_depth_table"]
    assert ld["all_checks_pass"] is True
    assert ld["failures"] == 0
    lrows = {r["n"]: r for r in ld["rows"]}
    assert lrows[5]["standard_D1_Q"] == 2 and lrows[5]["layout_min_D1_Q"] == 1
    assert lrows[5]["layout_tie_flag"] is True
    assert lrows[11]["standard_D1_Q"] == 30
    assert lrows[11]["layout_min_D1_Q"] == 15
    assert lrows[13]["standard_D1_Q"] == 20
    assert lrows[13]["layout_min_D1_Q"] == 5
    assert lrows[14]["standard_D1_Q"] == lrows[14]["layout_min_D1_Q"] == 13


def test_composition_and_layout_non_subadditivity(results):
    comp = results["composition_certificate"]
    assert comp["all_checks_pass"] is True
    assert comp["total_failures"] == 0
    ls = results["layout_subadditivity_report"]
    assert ls["all_checks_pass"] is True
    assert ls["rho_circ_subadditive_on_all_pairs_n_le_6"] is True
    assert ls["rho_circ_counterexamples_exist"] is True
    assert ls["rho_span_counterexamples_exist"] is True
    rows = {r["n"]: r for r in ls["rows"]}
    c7 = rows[7]["rho_circ_counterexample"]
    assert c7 == {"a": 2, "b": 25, "product": 50, "inv_a": 1, "inv_b": 1,
                  "inv_product": 3, "gap": 1, "pairs_checked": 59}
    c8 = rows[8]["rho_span_counterexample"]
    assert c8["a"] == 7 and c8["b"] == 37 and c8["product"] == 251
    assert c8["inv_a"] == 1 and c8["inv_b"] == 1 and c8["inv_product"] == 3
    for n in (4, 5, 6):
        assert rows[n]["rho_circ_counterexample"] is None
        assert rows[n]["rho_span_counterexample"] is None


def test_obstruction_register_and_degeneracies(results):
    reg = results["obstruction_register"]["register"]
    assert [r["id"] for r in reg] == [f"O{k}" for k in range(1, 12)]
    kinds = {r["id"]: r["kind"] for r in reg}
    assert "no-go" in kinds["O1"]
    assert "no-go" in kinds["O2"]
    assert "no-go" in kinds["O3"]
    assert "tie" in kinds["O4"]
    assert "bridge" in kinds["O5"]
    assert "gap" in kinds["O6"]
    assert "non-monotone" in kinds["O11"]
    assert len(results["obstruction_register"]["open_questions"]) >= 6
    # identity/tau=0 convention and n=4 degeneracy are declared and certified
    uc = {r["n"]: r for r in results["unit_inverse_census"]["rows"]}
    assert uc[4]["fixed_units"] == 8 and uc[4]["distinct_pairs"] == 0
    assert "identity_tau0" in results["conventions"]["definitions"]


def test_sources_and_provenance(results):
    srcs = {s["key"]: s for s in results["sources"]}
    assert srcs["HSMR2019"]["doi"] == "10.1016/j.amc.2019.03.060"
    assert srcs["HSMR2019"]["response_id"] == "my0ych3qdtfs16"
    assert "Theorem 4" in srcs["HSMR2019"]["used"]
    assert len(srcs["HSMR2019"]["quotes"]) == 1
    assert len(srcs["HSMR2019"]["quotes"][0]["quote_sha256"]) == 64
    assert srcs["DELREY2013"]["response_id"] == "my0ycmcovujbef"
    assert "Proposition 1" in srcs["DELREY2013"]["used"]
    assert srcs["MOW1984"]["doi"] == "10.1007/BF01223745"
    assert srcs["MOW1984"]["response_id"] == "search_snippet_only"
    for s in results["sources"]:
        assert s.get("url") and s.get("response_id")
        assert "caveat" in s and s["caveat"].strip()
        assert len(s["quotes"]) >= 1
        for q in s["quotes"]:
            assert len(q["quote_sha256"]) == 64
    prov = results["provenance_sha256"]
    for rel in ("ROUND18_BRIEF.md",
                "experiments/round18_ca_spacetime/notes.md",
                "experiments/round18_ca_nonlinear/notes.md",
                "experiments/round18_ca_bridge/notes.md",
                "experiments/round18_ca_bridge_audit/notes.md",
                "experiments/round18_heterodox3/notes.md"):
        assert rel in prov
        assert _sha256(ROOT / rel) == prov[rel]


def test_summary_all_checks_pass(results):
    s = results["summary"]
    assert s["check_count"] == 16
    assert s["check_count"] == len(s["checks"])
    assert s["checks_passed"] == s["check_count"]
    assert s["all_checks_passed"] is True
    assert all(c["ok"] for c in s["checks"])
    names = [c["name"] for c in s["checks"]]
    assert "C16_layout_non_subadditivity" in names
