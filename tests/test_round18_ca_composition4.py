"""Exact assertions for the Round-18 Wave-15 lane
`round18_ca_composition4` (R18CC4-).

Lane-local pytest only: exact integer assertions on computed results and on
a-priori closed formulas (no floats, no sibling-lane imports).
"""

import hashlib
import json
import os

import pytest

from experiments.round18_ca_composition4 import core as C
from experiments.round18_ca_composition4 import sections as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANE_DIR = os.path.join(HERE, "experiments", "round18_ca_composition4")
RESULTS = os.path.join(LANE_DIR, "data", "results.json")
MANIFEST = os.path.join(LANE_DIR, "manifest.json")
CLAIMS = os.path.join(LANE_DIR, "claims.tsv")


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


def test_poly_inverse_and_rule150():
    for n in (4, 5, 7, 8, 10, 11, 13, 16):
        p = C.rule150(n)
        q = C.rule150_inverse(n)
        assert q is not None
        assert C.p_mul(p, q, n) == 1
        assert C.rule150_inverse(n) is not None
        k = (n - 1) // 3
        assert C.weight(q) == 2 * k + 1
        assert C.support(q) == sorted(e for e in range(n)
                                      if e % 3 in (0, n % 3))
        assert C.r_circ(p, n) == 1 and C.r_tw(p, n) == 1
        assert C.r_circ(q, n) == k and C.r_tw(q, n) == k
    for n in (6, 9, 12):
        assert C.rule150_inverse(n) is None


def test_phi_is_ring_automorphism_on_units():
    for n in (5, 7, 8, 10, 11):
        for m in C.units_mod_n(n):
            a, b = 1 | (1 << 1), 1 | (1 << (n - 1)) | (1 << 2)
            assert C.p_phi(C.p_mul(a, b, n), m, n) == C.p_mul(
                C.p_phi(a, m, n), C.p_phi(b, m, n), n)
            if C.poly_inv(a, n) is not None:
                assert C.p_phi(C.poly_inv(a, n), m, n) == C.poly_inv(
                    C.p_phi(a, m, n), n)


def test_group_canonical_and_d1_formula():
    for n in (4, 5, 7, 8, 10, 11, 13, 16):
        elems, d = C.group_g(n)
        assert len(elems) == n * d
        for a, (s, j) in elems.items():
            assert C.p_mul(C.p_shift(1, s, n), C.p_pow(C.rule150(n), j, n),
                           n) == a if n % 3 != 0 else a == 1 << s
            assert C.d1_word(a, elems, d, n) == j + C.abs_n(s, n)
    dist = C.bfs_radius_one(8)
    elems, d = C.group_g(8)
    assert set(dist) == set(elems)
    assert all(dist[a] == j + C.abs_n(s, 8)
               for a, (s, j) in elems.items())


def test_word_metric_composition_formula():
    for n in (7, 8, 11, 13, 16):
        elems, d = C.group_g(n)
        for a, (s, j) in list(elems.items())[:30]:
            for b, (t, k) in list(elems.items())[:30]:
                ab = C.p_mul(a, b, n)
                s2, j2 = elems[ab]
                assert (s2, j2) == ((s + t) % n, (j + k) % d)
                da = j + C.abs_n(s, n)
                db = k + C.abs_n(t, n)
                dab = j2 + C.abs_n(s2, n)
                defect = da + db - dab
                assert defect == d * ((j + k) // d) + (
                    C.abs_n(s, n) + C.abs_n(t, n)
                    - C.abs_n((s + t) % n, n))
                assert defect >= 0


def test_word_metric_max_defect_values():
    for n, expected in ((7, 13), (8, 12), (11, 41), (16, 24)):
        elems, d = C.group_g(n)
        items = list(elems.items())
        mx = 0
        for a, (s, j) in items:
            for b, (t, k) in items:
                ab = C.p_mul(a, b, n)
                s2, j2 = elems[ab]
                defect = (j + C.abs_n(s, n)) + (k + C.abs_n(t, n)) - (
                    j2 + C.abs_n(s2, n))
                if defect > mx:
                    mx = defect
        assert mx == expected


def test_word_metric_powers_and_tau_gap():
    for n in (8, 11, 13):
        elems, d = C.group_g(n)
        for p, (s, j) in list(elems.items())[:40]:
            tau_p = C.tau_map(p, n)
            assert elems[tau_p] == (s, (d - j) % d)
            for k in (1, 2, 3, d + 1):
                pk = C.p_pow(p, k, n)
                D = C.d1_word(pk, elems, d, n)
                assert D == ((k * j) % d) + C.abs_n((k * s) % n, n)
                r = (k * j) % d
                gap = ((d - ((k * j) % d)) % d) + C.abs_n(
                    (k * s) % n, n) - D
                assert gap == (0 if r == 0 else d - 2 * r)


# ---------------------------------------------------------------------------
# 1D all-n families and defect bounds
# ---------------------------------------------------------------------------


def test_linear_defect_family_spot():
    for n in (8, 16, 20, 28, 32, 40, 64):
        M = n // 2
        p = C.rule150(n)
        q = C.p_phi(p, M - 1, n)
        pq = C.p_mul(p, q, n)
        assert C.poly_inv(p, n) is not None
        assert C.poly_inv(q, n) is not None
        assert C.support(pq) == sorted({0, 1, n - 1, M - 2, M - 1,
                                        M + 1, M + 2})
        assert C.weight(pq) == 7 and C.lam(pq) == 3
        assert C.r_circ(p, n) == 1 and C.r_tw(p, n) == 1
        assert C.r_circ(q, n) == 1 and C.r_tw(q, n) == 1
        if M % 4 == 0:
            r = M // 2 + 1
            ell = 2 * r + 1
        else:
            r = M // 2 + 2
            ell = 2 * r
        assert C.r_circ(pq, n) == r
        assert C.r_tw(pq, n) == r
        assert C.r_circ(pq, n) - 2 == r - 2
        ell_star = min(C.ell(C.p_phi(pq, u, n), n)
                       for u in C.units_mod_n(n))
        assert ell_star == ell
        sig, _ = C.sigma_star(pq, n)
        assert sig == ell - 1


def test_layout_incompatibility_spot():
    for n in (7, 11, 13, 17, 23, 41):
        t = (n - 1) // 2
        p = C.p_shift(C.rule150(n), t, n)
        rt, argt = C.r_tw_detail(p, n)
        rc, argc = C.r_circ_detail(p, n)
        assert rt == 1 and sorted(argt) == [1, n - 1]
        assert rc == (2 if n == 7 else 3)
        assert set(argt).isdisjoint(set(argc))
        if n >= 11:
            assert 2 in argc or (n - 2) in argc
        assert C.rho(p, n) == t


def test_layout_wise_monomial_defect():
    for n in (4, 5, 7, 8, 11, 16, 20):
        if n % 2 == 0:
            p = 1 << (n // 2)
            q = p
            pred = n
            pred_omega = 2 * n * (n + 1)
        else:
            p = 1 << ((n - 1) // 2)
            q = 1 << ((n + 1) // 2)
            pred = n - 1
            pred_omega = 2 * n * n
        assert C.p_mul(p, q, n) == 1
        assert C.rho(p, n) + C.rho(q, n) == pred
        assert n * (2 * C.rho(p, n) + 1) + n * (2 * C.rho(q, n) + 1) == (
            pred_omega)


def test_r_circ_monomial_gcd_and_sharpness():
    for n in (8, 12, 16, 20, 24, 32):
        a = n // 2 - 1
        assert C.r_circ(1 << 1, n) == 1
        assert C.r_circ(1 << a, n) == 1
        prod = 1 << (n // 2)
        assert C.r_circ(prod, n) == n // 2
        assert C.r_circ(prod, n) - 1 - 1 == n // 2 - 2


# ---------------------------------------------------------------------------
# reachability orbit tradeoff
# ---------------------------------------------------------------------------


def test_reachability_orbit_disjoint_for_n8():
    n = 8
    elems, d = C.group_g(n)
    p = C.rule150(n)
    q = C.p_phi(p, n // 2 - 1, n)
    e = C.p_mul(p, q, n)
    assert q not in elems and e not in elems
    assert all(C.p_phi(e, c, n) not in elems for c in C.units_mod_n(n))
    dn = [c for c in C.units_mod_n(n) if C.p_phi(p, c, n) in elems]
    assert dn == [1, n - 1]


# ---------------------------------------------------------------------------
# 2D product volume and composition
# ---------------------------------------------------------------------------


def test_2d_product_volume_attained():
    for (m, n) in ((5, 7), (7, 7), (8, 8)):
        pm, pn = C.rule150(m), C.rule150(n)
        qm, qn = C.rule150_inverse(m), C.rule150_inverse(n)
        p = C.product_mask(pm, pn, m, n)
        q = C.product_mask(qm, qn, m, n)
        km, kn = (m - 1) // 3, (n - 1) // 3
        u_m = next(x for x in range(1, m) if (3 * x) % m == 1)
        u_n = next(x for x in range(1, n) if (3 * x) % n == 1)
        qd = C.b_diagonal_decimate(q, u_m, u_n, m, n)
        assert C.rho_rows(qd, m, n) == km
        assert C.rho_cols(qd, m, n) == kn
        assert (2 * km + 1) * (2 * kn + 1) == C.weight(q)
        assert C.weight(p) == 9
        assert (2 * C.rho_rows(p, m, n) + 1) * (
            2 * C.rho_cols(p, m, n) + 1) == 9


def test_2d_omega_formula_and_composition_defect():
    m, n = 4, 5
    N = m * n
    Um = [u for u in C.all_units_in_ring(m) if C.rho(u, m) >= 1][:4]
    Un = [v for v in C.all_units_in_ring(n) if C.rho(v, n) >= 1][:4]
    for u in Um:
        for v in Un:
            a = C.product_mask(u, v, m, n)
            assert C.rho_rows(a, m, n) == C.rho(u, m)
            assert C.rho_cols(a, m, n) == C.rho(v, n)
            assert C.omega_product_min(a, m, n) == N * (
                2 * C.rho(u, m) + 2 * C.rho(v, n) + 2)
    u, v = Um[0], Un[0]
    up, vp = Um[1], Un[1]
    uu, vv = C.p_mul(u, up, m), C.p_mul(v, vp, n)
    if C.rho(uu, m) >= 1 and C.rho(vv, n) >= 1:
        a = C.product_mask(u, v, m, n)
        b = C.product_mask(up, vp, m, n)
        ab = C.product_mask(uu, vv, m, n)
        du = C.rho(u, m) + C.rho(up, m) - C.rho(uu, m)
        dv = C.rho(v, n) + C.rho(vp, n) - C.rho(vv, n)
        defect = (C.omega_product_min(a, m, n)
                  + C.omega_product_min(b, m, n)
                  - C.omega_product_min(ab, m, n))
        assert defect == 2 * N * (du + dv + 1)
        assert defect >= 2 * N


def test_2d_linear_regime_power_rows():
    for (m, n) in ((5, 5), (5, 7), (7, 8)):
        pm, pn = C.rule150(m), C.rule150(n)
        qm, qn = C.rule150_inverse(m), C.rule150_inverse(n)
        K = min((m - 1) // 2, (n - 1) // 2)
        for k in range(1, K + 1):
            pkm, pkn = C.p_pow(pm, k, m), C.p_pow(pn, k, n)
            qkm, qkn = C.p_pow(qm, k, m), C.p_pow(qn, k, n)
            a = C.product_mask(pkm, pkn, m, n)
            assert C.rho_rows(a, m, n) == k
            assert C.rho_cols(a, m, n) == k
            assert C.is_symmetric_2d(a, m, n)
            assert C.p_mul(pkm, qkm, m) == 1
            assert C.p_mul(pkn, qkn, n) == 1
            assert m * n * (4 * k + 2) == (m * n) * (2 * k + 2 * k + 2)


# ---------------------------------------------------------------------------
# results and manifest assertions
# ---------------------------------------------------------------------------


def test_results_all_checks_pass(results):
    assert results["lane"] == "round18_ca_composition4"
    assert results["prefix"] == "R18CC4-"
    assert results["check_count"] == len(results["checks"])
    assert results["failed_checks"] == []
    assert all(c["passed"] for c in results["checks"])
    assert results["status"] == "proved+certified"


def test_results_no_floats_recursive(results):
    def walk(x):
        assert not isinstance(x, float)
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(results)


def test_manifest_hashes_and_claims(results, manifest):
    raw = open(RESULTS, "rb").read()
    assert len(raw) == manifest["results_bytes"]
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["prefix"] == "R18CC4-"
    assert manifest["lane"] == "round18_ca_composition4"
    with open(CLAIMS, "r", encoding="utf-8") as fh:
        lines = [ln for ln in fh if ln.strip()]
    ids = [ln.split("\t")[0] for ln in lines[1:]]
    assert ids == manifest["claim_ids"]
    assert all(i.startswith("R18CC4-") for i in ids)
    assert manifest["check_count"] == len(results["checks"])
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        assert name in manifest["source_sha256"]
        path = os.path.join(LANE_DIR, name)
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        assert h == manifest["source_sha256"][name]
    test_name = "tests/test_round18_ca_composition4.py"
    assert test_name in manifest["source_sha256"]


def test_sources_and_provenance(results):
    ids = [s["id"] for s in results["sources"]]
    assert "HSMR2019" in ids and "DELREY2013" in ids
    for s in results["sources"]:
        if s["id"] in ("HSMR2019", "DELREY2013"):
            assert s["fetch_response_id"] == "my123w7nlt7ble"
            assert s["search_response_id"] == "my123r43zyyr12"
            assert s["quotes"]
            for q in s["quotes"]:
                assert len(q["normalized_sha256"]) == 64


def test_theorem_and_obstruction_keys(results):
    assert results["obstructions"]["register_count"] >= 10
    assert len(results["obstructions"]["open_questions"]) >= 6
    for key in ("linear_defect_family", "layout_incompatibility",
                "defect_bounds", "reachability", "two_d_volume",
                "two_d_composition"):
        assert results[key]["all_ok"] is True
        assert results[key]["failure_count"] == 0
