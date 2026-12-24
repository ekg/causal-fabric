"""Exact assertions for the Round-18 lane `round18_ca_analytic` (R18CAA-).

Lane-local pytest only: exact integer assertions on the computed results and on
the a-priori closed formulas (no floats, no sibling-lane imports).
"""

import json
import os

import pytest

from experiments.round18_ca_analytic import core as C
from experiments.round18_ca_analytic import run_all as R
from experiments.round18_ca_analytic import sections as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANE_DIR = os.path.join(HERE, "experiments", "round18_ca_analytic")
RESULTS = os.path.join(LANE_DIR, "data", "results.json")
MANIFEST = os.path.join(LANE_DIR, "manifest.json")


@pytest.fixture(scope="module")
def results():
    assert os.path.exists(RESULTS), "run the lane runner first"
    with open(RESULTS, "r", encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture(scope="module")
def manifest():
    with open(MANIFEST, "r", encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# core algebra
# ---------------------------------------------------------------------------


def test_rule150_inverse_closed_form_small():
    # n = 7: Q_7 = 1 + S^3 + S^-3 + S^6 + S^-6
    p = S.rule150(7)
    q = C.inverse(p, 7)
    assert q is not None
    assert C.pmul(p, q, 7) == 1
    assert C.weight(q) == 5
    assert C.R_star(p, 7) == 1
    assert C.R_star(q, 7) == 2 == C.Lambda(q, 7)
    assert C.rho(q, 7) == 3


def test_rule150_not_unit_when_3_divides_n():
    for n in (6, 9, 12):
        assert C.inverse(S.rule150(n), n) is None


def test_intrinsic_radius_floor_n_minus_1_over_3():
    for n in (5, 7, 8, 10, 11, 13, 14, 16, 19, 23, 25, 32, 47, 53, 59, 64):
        if n % 3 == 0:
            continue
        q = C.inverse(S.rule150(n), n)
        assert C.R_star(S.rule150(n), n) == 1
        assert C.R_star(q, n) == (n - 1) // 3


def test_lambda_lower_bound_and_monomial_degeneracy():
    # Lambda = |supp|//2, monomials give R^* = Lambda = 0
    for n in (4, 5, 7):
        assert C.R_star(1, n) == 0 and C.Lambda(1, n) == 0
        assert C.R_star(1 << 2, n) == 0
    p = S.rule150(7)
    assert C.Lambda(p, 7) == C.R_star(p, 7) == 1


def test_s_window_arc_parity_rule():
    # s = 5, n = 11: t = 9, k = (5*9-1)/11 = 4 (even) -> L = t = 9
    s, n = 5, 11
    p = S.window_poly(s, n)
    q = C.inverse(p, n)
    t = S.inv_mod(s, n)
    k = (s * t - 1) // n
    assert (t, k) == (9, 4)
    assert C.weight(q) == t
    assert C.R_star(q, n) == (t - 1) // 2
    # s = 5, n = 14: t = 3, k = 1 (odd) -> L = n - t = 11
    s, n = 5, 14
    p = S.window_poly(s, n)
    q = C.inverse(p, n)
    t = S.inv_mod(s, n)
    k = (s * t - 1) // n
    assert (t, k) == (3, 1)
    assert C.weight(q) == n - t
    assert C.R_star(q, n) == (n - t - 1) // 2 == 5


def test_uncertainty_layoutwise_sharp():
    # Rule 150 standard layout saturates rho_m(p) + rho_m(q) = ceil(n/2)
    for n in (5, 7, 8, 11):
        p = S.rule150(n)
        q = C.inverse(p, n)
        assert C.rho(p, n) + C.rho(q, n) == S.tri(n)
        # and it is the minimum over layouts
        assert min(C.rho(C.decimate(p, m, n), n)
                   + C.rho(C.decimate(q, m, n), n)
                   for m in C.units(n)) == S.tri(n)


def test_intrinsic_non_subadditivity_witness():
    n, p, q = 8, 0b111, 0b100101
    assert C.inverse(p, n) is not None and C.inverse(q, n) is not None
    assert C.R_star(p, n) == 1 and C.R_star(q, n) == 1
    assert C.R_star(C.pmul(p, q, n), n) == 3
    # layout-wise subadditivity still holds in every layout
    pq = C.pmul(p, q, n)
    for m in C.units(n):
        assert C.rho(C.decimate(pq, m, n), n) <= (
            C.rho(C.decimate(p, m, n), n) + C.rho(C.decimate(q, m, n), n))


def test_power_collapse_P11_fourth():
    p = S.rule150(11)
    p4 = C.ppow(p, 4, 11)
    assert p4 == (1 | (1 << 4) | (1 << 7))
    assert C.R_star(p, 11) == 1 and C.R_star(p4, 11) == 1
    assert any(C.decimate(p, m, 11) == p4 for m in C.units(11))


def test_window_classes_linear_vs_nonlinear():
    lin = C.transducer_classes([-1, 0, 1], [1, 1, 1], 7)
    assert lin["classes"] == 4 and lin["transition_well_defined"]
    nl = C.nonlinear_state_classes(1)
    assert nl["classes"] == 3
    assert C.nonlinear_state_classes(150)["classes"] == 4


# ---------------------------------------------------------------------------
# results.json / manifest integrity
# ---------------------------------------------------------------------------


def test_all_checks_pass(results):
    assert results["status"] == "proved"
    assert results["failed_checks"] == []
    assert results["check_count"] == 10
    assert all(c["passed"] for c in results["checks"])


def test_no_floats_in_results(results):
    def scan(o):
        if isinstance(o, float):
            return False
        if isinstance(o, dict):
            return all(scan(v) for v in o.values())
        if isinstance(o, list):
            return all(scan(v) for v in o)
        return True
    assert scan(results)


def test_manifest_hashes_and_counts(manifest):
    import hashlib
    with open(RESULTS, "rb") as fh:
        rb = fh.read()
    assert manifest["results_sha256"] == hashlib.sha256(rb).hexdigest()
    assert manifest["results_bytes"] == len(rb)
    assert manifest["claim_count"] == 14
    assert manifest["prefix"] == "R18CAA-"
    for rel, h in manifest["source_sha256"].items():
        path = os.path.join(HERE, rel) if rel.startswith("tests/") else \
            os.path.join(LANE_DIR, rel)
        with open(path, "rb") as fh:
            assert hashlib.sha256(fh.read()).hexdigest() == h, rel


def test_claims_tsv_schema():
    path = os.path.join(LANE_DIR, "claims.tsv")
    with open(path, "r", encoding="utf-8") as fh:
        lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
    header = lines[0].split("\t")
    assert header == ["id", "claim", "status", "evidence", "source",
                      "assumptions", "strongest_objection", "owner", "round"]
    ids = []
    for ln in lines[1:]:
        f = ln.split("\t")
        assert len(f) == 9, ln[:60]
        assert f[0].startswith("R18CAA-")
        assert f[7] == "round18-ca-analytic" and f[8] == "18"
        ids.append(f[0])
    assert ids == ["R18CAA-%02d" % i for i in range(1, 15)]


def test_discipline_scan(results):
    assert results["discipline_scan"], "ast scan missing"
    for row in results["discipline_scan"]:
        assert row["ok"], row
        assert row["float_literals"] == 0
        assert row["forbidden_imports"] == []
        assert row["sibling_imports"] == []


# ---------------------------------------------------------------------------
# section-level exact assertions
# ---------------------------------------------------------------------------


def test_s_window_rows_all_ok(results):
    sw = results["s_window_theorem"]
    assert sw["all_ok"] and sw["failures"] == []
    assert sw["row_count"] == 82
    for r in sw["rows"]:
        assert r["ok"]
        assert r["L_actual"] == r["L_predicted"]
        assert r["R_star_p"] == (r["s"] - 1) // 2
        assert r["R_star_q"] == (r["L_actual"] - 1) // 2
        p = S.window_poly(r["s"], r["n"])
        q = C.inverse(p, r["n"])
        assert q is not None and C.pmul(p, q, r["n"]) == 1
        assert C.weight(q) == r["L_actual"]


def test_classification_rows(results):
    rows = results["classification"]["rows"]
    assert results["classification"]["all_ok"]
    expect_r1 = {4: 4, 5: 10, 6: 0, 7: 21, 8: 16, 9: 0, 10: 20, 11: 55,
                 12: 0}
    for r in rows:
        assert r["ok"]
        assert r["R_star_1_count"] == expect_r1[r["n"]]


def test_separation_table(results):
    sep = results["intrinsic_separation"]
    assert sep["row_count"] == 16
    rows = {r["n"]: r for r in sep["rows"]}
    assert rows[5]["R_star_P"] == rows[5]["R_star_Q"] == 1
    assert not rows[5]["separates_intrinsically"]
    for n in (7, 8, 10, 11, 13, 14, 16, 19, 23, 25, 32, 47, 53, 59, 64):
        r = rows[n]
        rq = (n - 1) // 3
        assert r["R_star_P"] == 1 and r["R_star_Q"] == rq
        assert r["Lambda_Q"] == rq and r["Lambda_P"] == 1
        assert r["Omega_star_P"] == 3 * n
        assert r["Omega_star_Q"] == n * (2 * rq + 1)
        assert r["D_star_R0_1_Q"] == rq
        assert r["states_star_P"] == 4
        assert r["states_star_Q"] == 1 << (2 * rq)
        assert r["sigma_star_Q"] == 2 * rq
        assert r["joint_range_star"] == S.tri(n)
        assert r["separates_intrinsically"]
    deg = sep["degeneracies"]
    assert deg["n4"]["P_equals_Q"] and deg["n4"]["same_affine_orbit"]
    assert deg["n5"]["same_affine_orbit"]
    assert deg["identity"]["n7"]["identity_R_star"] == 0
    assert all(not x["P_is_unit"] and x["R_star_1_unit_count"] == 0
               for x in deg["three_divides"])


def test_census_and_uncertainty(results):
    cen = results["census"]
    assert cen["all_ok"]
    assert cen["uncertainty"]["violations"] == 0
    assert cen["uncertainty"]["checks"] == 19992
    assert cen["Lambda_violations"] == 0
    assert cen["sigma_star_violations"] == 0
    rows = {r["n"]: r for r in cen["rows"]}
    # max intrinsic ratio at the declared census cap n <= 12
    assert rows[7]["max_ratio_pair"] == [2, 1]
    assert rows[8]["max_ratio_pair"] == [2, 1]
    assert rows[10]["max_ratio_pair"] == [3, 1]
    assert rows[11]["max_ratio_pair"] == [3, 1]
    assert rows[12]["max_ratio_pair"] == [4, 2]
    # Rule-150 ratio is attained at n = 7, 8, 10, 11
    for n in (7, 8, 10, 11):
        w = rows[n]["max_ratio_witness"]
        assert w["R_star_p"] == 1
        assert w["R_star_q"] == (n - 1) // 3
    assert rows[8]["pair_types"] == [[0, 0], [1, 2], [2, 2], [2, 3], [3, 3]]
    assert rows[6]["pair_types"] == [[0, 0], [2, 2]]


def test_composition_rows(results):
    comp = results["composition"]
    assert comp["all_ok"]
    assert comp["layoutwise_violations"] == 0
    assert comp["intrinsic_R_star_not_subadditive"]
    assert comp["intrinsic_subadditivity_violations"] == 128
    for w in comp["witnesses"]:
        assert w["units"] and w["violates_subadditivity"]
        assert w["R_star_pq"] > w["R_star_p"] + w["R_star_q"]


def test_powers_and_transducer(results):
    pw = results["powers"]
    assert pw["all_ok"]
    assert pw["collapse_witness"]["is_decimation_of_P"]
    assert pw["collapse_witness"]["R_star_P_pow4"] == 1
    rows = {r["n"]: r for r in pw["rows"]}
    assert rows[11]["R_star_P_powers"][:4] == [1, 1, 3, 1]
    assert rows[5]["R_star_P_powers"][2] == 0  # P_5^3 = 1
    tr = results["transducer"]
    assert tr["all_ok"]
    for w in tr["word_checks"]:
        assert w["output_mismatches"] == 0
    nl = {x["rule"]: x["classes"] for x in tr["nonlinear_rule_classes"]}
    assert nl == {1: 3, 127: 3, 128: 3, 254: 3, 45: 4, 150: 4}


def test_spectra_results(results):
    sp = results["spectra"]
    assert sp["all_ok"]
    ex = {r["n"]: r for r in sp["exhaustive"]}
    assert ex[5]["cuts"] == 1022 and ex[7]["cuts"] == 16382
    assert ex[8]["cuts"] == 65534
    for r in sp["exhaustive"]:
        assert r["lambda_mismatches"] == 0 and r["distinct_tensors"]
    for r in sp["sampled_small_side"]:
        assert r["lambda_mismatches"] == 0
    for g in sp["gram_spots"]:
        assert g["ok"] and g["cuts"] in (55, 105)
    ns = {r["n"]: r for r in sp["nonsymmetric_labeled"]}
    assert ns[4]["nonsymmetric_labeled_failures"] == 4
    assert ns[5]["nonsymmetric_labeled_failures"] == 12
    assert ns[4]["symmetric_labeled_failures"] == 0
    assert ns[5]["symmetric_labeled_failures"] == 0


def test_abstraction_lower_bound_direct():
    # direct check of L1 for a few masks: Lambda <= R^* <= rho (standard layout)
    for n in (5, 7, 8):
        for a in range(1, 1 << n):
            if C.inverse(a, n) is None:
                continue
            assert C.Lambda(a, n) <= C.R_star(a, n) <= C.rho(a, n)


def test_obstruction_register(results):
    obs = results["obstructions"]
    ids = [o["id"] for o in obs["register"]]
    assert ids == ["O1", "O2", "O3", "O4", "O5", "O6", "O7", "O8"]
    assert len(obs["open_questions"]) == 6
    assert results["conventions"]["caps"] == S.CAPS
    assert R.PREFIX == "R18CAA-"
