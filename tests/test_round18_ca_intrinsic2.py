"""Exact assertions for the Round-18 Wave-8 lane `round18_ca_intrinsic2`
(R18CI2-).

Lane-local pytest only: exact integer assertions on the computed results and on
the a-priori closed formulas (no floats, no sibling-lane imports).
"""

import hashlib
import json
import os
from math import gcd

import pytest

from experiments.round18_ca_intrinsic2 import core as C
from experiments.round18_ca_intrinsic2 import sections as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANE_DIR = os.path.join(HERE, "experiments", "round18_ca_intrinsic2")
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
# core algebra and refined coordinates
# ---------------------------------------------------------------------------


def test_rule150_inverse_and_three_divides_n():
    p = S.rule150_centered(11)
    q = C.inverse(p, 11)
    assert q is not None and C.pmul(p, q, 11) == 1
    assert C.weight(q) == 7
    assert C.R_circ(p, 11) == C.R_tw(p, 11) == 1
    assert C.R_circ(q, 11) == C.R_tw(q, 11) == 3 == (11 - 1) // 3
    for n in (6, 9, 12):
        assert C.inverse(S.rule150_centered(n), n) is None


def test_r_circ_vs_r_tw_distinction_and_order():
    # p = 1 + S + S^2 in R_5: untwisted radius 2, twisted radius 1
    assert C.R_circ(0b111, 5) == 2
    assert C.R_tw(0b111, 5) == 1
    assert C.Lambda(0b111, 5) == 1
    assert C.rho(0b111, 5) == 2
    # centred Rule 150 cell-relabeling decimations have R_circ = 1
    assert C.R_circ(S.rule150_centered(5), 5) == 1
    for n in range(4, 10):
        for a in range(1, 1 << n):
            if C.inverse(a, n) is None:
                continue
            assert (C.Lambda(a, n) <= C.R_tw(a, n) <= C.R_circ(a, n)
                    <= C.rho(a, n))


def test_monomial_formulas():
    for n in (4, 5, 7, 8, 9, 10):
        for t in range(n):
            m = 1 << t
            assert C.R_circ(m, n) == (0 if t == 0 else gcd(t, n))
            assert C.R_tw(m, n) == 0
    # S * S^3 = S^4 in R_8 violates R_circ subadditivity
    assert C.pmul(2, 8, 8) == 16
    assert C.R_circ(16, 8) == 4 > C.R_circ(2, 8) + C.R_circ(8, 8)


def test_s_window_arc_and_coincidence():
    # s = 5, n = 19: k = 1 odd -> complement of the arc of length t = 4
    s, n = 5, 19
    p = S.window_poly(s, n)
    q = C.inverse(p, n)
    t = S.inv_mod(s, n)
    k = (s * t - 1) // n
    assert (t, k) == (4, 1)
    arc = 0
    for j in range(t):
        arc ^= 1 << ((s * j) % n)
    assert q == (arc ^ C.pmask(n))
    assert C.weight(q) == n - t == 15
    pc = S.centered_window(s, n)
    qc = C.inverse(pc, n)
    assert C.R_circ(pc, n) == C.R_tw(pc, n) == 2
    assert C.R_circ(qc, n) == C.R_tw(qc, n) == 7
    # s = 5, n = 37: R sum 9 < 13 = Rule-150 value at n = 37
    pc37 = S.centered_window(5, 37)
    qc37 = C.inverse(pc37, 37)
    assert C.R_circ(pc37, 37) + C.R_circ(qc37, 37) == 9
    rule37 = S.rule150_centered(37)
    q37 = C.inverse(rule37, 37)
    assert C.R_circ(rule37, 37) + C.R_circ(q37, 37) == 13


def test_dilation_functor_formulas():
    # n = 21 = 3 * 7: lifted Rule-150 pair from R_7 has R_circ = (3, 6)
    d, n = 7, 21
    pd = S.rule150_centered(d)
    qd = C.inverse(pd, d)
    P = C.dilate_from(pd, d, n)
    Q = C.dilate_from(qd, d, n)
    assert C.pmul(P, Q, n) == 1
    assert C.is_symmetric(P, n) and C.is_symmetric(Q, n)
    assert C.R_circ(P, n) == C.R_tw(P, n) == 3
    assert C.R_circ(Q, n) == C.R_tw(Q, n) == 6
    assert C.ell_star(P, n) == 7 and C.ell_star(Q, n) == 13
    # Sigma^* scaling and even-d equality family
    assert S.Sigma_star_pair(P, Q, n) == 3 * S.Sigma_star_pair(pd, qd, d)
    d2, n2 = 8, 24
    P2 = C.dilate_from(S.rule150_centered(d2), d2, n2)
    Q2 = C.dilate_from(C.inverse(S.rule150_centered(d2), d2), d2, n2)
    assert S.Sigma_star_pair(P2, Q2, n2) == S.tri(n2)


def test_radius1_classification_small():
    n = 7
    units = C.units(n)
    rcirc1 = {1 | (1 << m) | (1 << ((n - m) % n)) for m in units}
    assert len(rcirc1) == len(units) // 2 == 3
    for p in rcirc1:
        assert C.R_circ(p, n) == 1 and C.R_tw(p, n) == 1
        q = C.inverse(p, n)
        assert C.R_circ(q, n) == C.R_tw(q, n) == C.Lambda(q, n) == 2
    assert C.inverse(S.rule150_centered(6), 6) is None
    # n = 4 and n = 5 are the only (1,1) pairs in the census
    for nn in (4, 5):
        p = S.rule150_centered(nn)
        q = C.inverse(p, nn)
        assert C.R_circ(p, nn) == C.R_circ(q, nn) == 1


def test_uncertainty_minimum_not_sharp_at_six():
    best6, wit6 = C.common_uncertainty_min(6, 6)
    assert best6 == 4 > S.tri(6) == 3
    assert C.pmul(wit6["p"], wit6["q"], 6) == 1
    assert wit6["cost_p"] + wit6["cost_q"] == best6
    best7, _ = C.common_uncertainty_min(7, 7)
    assert best7 == S.tri(7) == 4
    best15, _ = C.common_uncertainty_min(15, 15)
    assert best15 == 9 > S.tri(15) == 8


def test_communication_volume_uncertainty_small():
    for n in (7, 8):
        bound = n * (2 * S.tri(n) + 2)
        for a in range(1, 1 << n):
            if C.inverse(a, n) is None or C.weight(a) == 1:
                continue
            q = C.inverse(a, n)
            for m in C.units(n):
                lhs = (n * (2 * C.rho(C.decimate(a, m, n), n) + 1)
                       + n * (2 * C.rho(C.decimate(q, m, n), n) + 1))
                assert lhs >= bound
    # sharp for Rule 150 in the standard layout
    n = 11
    p = S.rule150_centered(n)
    q = C.inverse(p, n)
    lhs = n * (2 * C.rho(p, n) + 1) + n * (2 * C.rho(q, n) + 1)
    assert lhs == n * (2 * S.tri(n) + 2)


def test_composition_witnesses_and_positive_bounds():
    n, p, q = 10, 7, 73
    pq = C.pmul(p, q, n)
    assert pq == 511 and C.pmul(q, p, n) == 511
    assert (C.R_circ(p, n), C.R_circ(q, n), C.R_circ(pq, n)) == (2, 2, 5)
    assert (C.R_tw(p, n), C.R_tw(q, n), C.R_tw(pq, n)) == (1, 1, 4)
    assert (C.Lambda(p, n), C.Lambda(q, n), C.Lambda(pq, n)) == (1, 1, 4)
    assert (C.sigma_star(p, n), C.sigma_star(q, n),
            C.sigma_star(pq, n)) == (2, 2, 8)
    assert n * (2 * C.R_circ(pq, n) + 1) > (
        n * (2 * C.R_circ(p, n) + 1) + n * (2 * C.R_circ(q, n) + 1))
    # Lambda is not subadditive either (n = 8 witness)
    n8 = 8
    p8, q8 = 7, 37
    pq8 = C.pmul(p8, q8, n8)
    assert (C.Lambda(p8, n8), C.Lambda(q8, n8), C.Lambda(pq8, n8)) == (
        1, 1, 3)
    # positive Lambda support-product law and layout-wise rho subadditivity
    for a in range(1, 1 << n8):
        if C.inverse(a, n8) is None:
            continue
        for b in (7, 37, 251):
            if C.inverse(b, n8) is None:
                continue
            ab = C.pmul(a, b, n8)
            assert C.Lambda(ab, n8) <= (C.weight(a) * C.weight(b)) // 2
            for m in C.units(n8):
                assert C.rho(C.decimate(ab, m, n8), n8) <= (
                    C.rho(C.decimate(a, m, n8), n8)
                    + C.rho(C.decimate(b, m, n8), n8))


def test_frobenius_power_formula():
    # n = 8 (2^3): a = 0,1 give 1,2; a >= 2 collapses to identity
    p8 = S.rule150_centered(8)
    vals8 = [C.R_circ(C.ppow(p8, 1 << a, 8), 8) for a in range(4)]
    assert vals8 == [1, 2, 0, 0]
    # n = 10 = 2*5 (e=1, m>1): a = 0 gives 1, a >= 1 gives 2^e = 2
    p10 = S.rule150_centered(10)
    vals10 = [C.R_circ(C.ppow(p10, 1 << a, 10), 10) for a in range(4)]
    assert vals10 == [1, 2, 2, 2]
    # n = 20 = 4*5 (e=2): a = 0,1 give 1,2; a >= 2 gives 4
    p20 = S.rule150_centered(20)
    vals20 = [C.R_circ(C.ppow(p20, 1 << a, 20), 20) for a in range(5)]
    assert vals20 == [1, 2, 4, 4, 4]
    # odd n = 11: P stays 1 and Q stays floor((n-1)/3) = 3 for all a
    p11 = S.rule150_centered(11)
    q11 = C.inverse(p11, 11)
    for a in range(5):
        assert C.R_circ(C.ppow(p11, 1 << a, 11), 11) == 1
        assert C.R_circ(C.ppow(q11, 1 << a, 11), 11) == 3
    # P_11^4 is a decimation of P_11
    assert any(C.decimate(p11, m, 11) == C.ppow(p11, 4, 11)
               for m in C.units(11))


def test_range_capped_separation_values():
    n = 11
    p = S.rule150_centered(n)
    q = C.inverse(p, n)
    rp, rq = C.R_circ(p, n), C.R_circ(q, n)
    assert (rp, rq) == (1, 3)
    # P side exact for R0 = 1
    assert (rp + 0) // 1 == 1
    assert n * (2 * rp + 1) == 33
    # Q side lower bounds strictly exceed
    assert (rq + 1 - 1) // 1 == 3
    assert n * rq == 33 > n
    assert n * (2 * rq + rq) == 99 > 33


# ---------------------------------------------------------------------------
# results.json and manifest assertions
# ---------------------------------------------------------------------------


def test_results_checks_and_no_floats(results):
    assert results["lane"] == "round18_ca_intrinsic2"
    assert results["prefix"] == "R18CI2-"
    assert results["check_count"] == 12
    assert results["failed_checks"] == []
    assert all(c["passed"] for c in results["checks"])

    def no_float(obj):
        if isinstance(obj, float):
            return False
        if isinstance(obj, dict):
            return all(no_float(v) for v in obj.values())
        if isinstance(obj, list):
            return all(no_float(v) for v in obj)
        return True

    assert no_float(results)


def test_results_key_theorems(results):
    assert results["coordinates"]["all_ok"]
    assert results["s_window"]["all_ok"]
    assert results["s_window"]["row_count"] == 82
    assert results["dilation"]["all_ok"]
    assert results["radius1"]["all_ok"]
    assert results["uncertainty"]["all_ok"]
    assert results["uncertainty"]["failures"] == [6, 9, 15, 18]
    assert results["uncertainty"]["violations"] == 0
    assert results["composition"]["all_ok"]
    assert results["composition"]["positive_bound_failures"] == 0
    assert results["composition"]["layoutwise_violations"] == 0
    assert results["powers"]["all_ok"]
    assert results["powers"]["collapse_witness"]["is_decimation_of_P"]
    assert results["range_capped"]["all_ok"]


def test_results_sources_and_prior_art(results):
    ids = [s["id"] for s in results["sources"]]
    assert "HSMR2019" in ids and "TAO2005" in ids and "MOW1984" in ids
    hsmr = next(s for s in results["sources"] if s["id"] == "HSMR2019")
    assert "Theorem 1" in hsmr["theorems"]
    assert "Theorem 4" in hsmr["theorems"]
    assert results["startup_web_search"]["response_ids"] == ["my0zfjuy5h6hbh"]
    assert results["startup_web_search"]["fetch_response_ids"] == [
        "my0zfpf0cs3dw8"]


def test_manifest_hashes_and_claims(manifest):
    with open(RESULTS, "rb") as fh:
        raw = fh.read()
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    assert manifest["results_bytes"] == len(raw)
    for name, h in manifest["source_sha256"].items():
        if name.startswith("tests/"):
            path = os.path.join(HERE, name)
        else:
            path = os.path.join(LANE_DIR, name)
        with open(path, "rb") as fh:
            assert hashlib.sha256(fh.read()).hexdigest() == h, name
    assert manifest["claim_count"] == 14
    assert manifest["claim_ids"][0] == "R18CI2-01"
    assert manifest["claim_ids"][-1] == "R18CI2-14"
    assert manifest["check_count"] == 12
    assert manifest["failed_checks"] == []
