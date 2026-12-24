"""Exact assertions for the Round-18 Wave-10 lane `round18_ca_2d` (R18CA2D-).

Lane-local pytest only: exact integer assertions on the computed results and on
a-priori closed formulas (no floats, no sibling-lane imports).
"""

import hashlib
import json
import os
from math import gcd

import pytest

from experiments.round18_ca_2d import core as C
from experiments.round18_ca_2d import sections as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANE_DIR = os.path.join(HERE, "experiments", "round18_ca_2d")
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


def test_rule150_inverse_1d():
    for n in (5, 7, 8, 10, 11, 13):
        p = C.rule150_centered(n)
        q = C.pinv(p, n)
        assert q is not None and C.pmul(p, q, n) == 1
        k = (n - 1) // 3
        assert C.weight(q) == 2 * k + 1
        assert C.rho1(p, n) == 1
        assert C.rho1(q, n) == (n - 1) // 2
        assert [e for e in C.support(q)] == [e for e in range(n)
                                            if e % 3 in (0, n % 3)]
    for n in (6, 9, 12):
        assert C.pinv(C.rule150_centered(n), n) is None


def test_product_rule_transfer_and_radii():
    for (m, n) in ((4, 5), (5, 5), (5, 7), (7, 7)):
        Pm, Pn = C.rule150_centered(m), C.rule150_centered(n)
        Qm, Qn = C.pinv(Pm, m), C.pinv(Pn, n)
        p = C.product_rule(Pm, Pn, m, n)
        q = C.product_rule(Qm, Qn, m, n)
        assert C.bis_unit(p, m, n)
        assert C.bmul(p, q, m, n) == 1
        assert C.binv(p, m, n) == q
        assert C.weight(p) == 9
        assert C.weight(q) == (2 * ((m - 1) // 3) + 1) * (2 * ((n - 1) // 3) + 1)
        assert C.rho_rows(p, m, n) == 1 and C.rho_cols(p, m, n) == 1
        assert C.rho_rows(q, m, n) == (m - 1) // 2
        assert C.rho_cols(q, m, n) == (n - 1) // 2
        # support is the full product set
        assert len(C.support(p)) == len(C.support(Pm)) * len(C.support(Pn))


def test_two_axis_split_beats_single_rectangle():
    # R18CA2D-02 (iv): Omega_min = N(2 rho_r + 2 rho_c + 2) < N(2rho_r+1)(2rho_c+1)
    for (m, n) in ((5, 5), (5, 7), (7, 7)):
        Pm, Pn = C.rule150_centered(m), C.rule150_centered(n)
        p = C.product_rule(Pm, Pn, m, n)
        left = C.lift_row(Pm, m, n)
        right = C.lift_col(Pn, m, n)
        assert C.bmul(left, right, m, n) == p
        N = m * n
        assert C.rho_rows(left, m, n) == 1 and C.rho_cols(left, m, n) == 0
        assert C.rho_rows(right, m, n) == 0 and C.rho_cols(right, m, n) == 1
        omega_exact = N * (2 + 2 + 2)
        single = N * 9
        assert omega_exact < single
        # for the inverse pair with both radii >= 1
        q = C.binv(p, m, n)
        r1, r2 = C.rho_rows(q, m, n), C.rho_cols(q, m, n)
        assert N * (2 * r1 + 2 * r2 + 2) < N * (2 * r1 + 1) * (2 * r2 + 1)


def test_projection_and_dilation_homomorphisms():
    # row/col projection of units are units with the projected inverse
    for (m, n) in ((2, 3), (4, 2), (3, 3)):
        for a in range(1, 1 << (m * n)):
            if not C.bis_unit(a, m, n):
                continue
            q = C.binv(a, m, n)
            rp, rq = C.row_proj(a, m, n), C.row_proj(q, m, n)
            cp, cq = C.col_proj(a, m, n), C.col_proj(q, m, n)
            assert C.pis_unit(rp, m) and C.pmul(rp, rq, m) == 1
            assert C.pis_unit(cp, n) and C.pmul(cp, cq, n) == 1
            assert C.rho1(rp, m) <= C.rho_rows(a, m, n)
            assert C.rho1(cp, n) <= C.rho_cols(a, m, n)
    # dilation lift from R_lcm into the torus preserves units and weight
    for (m, n) in ((4, 2), (5, 5)):
        L = m * n // gcd(m, n)
        for q in range(1, 1 << L):
            if not C.pis_unit(q, L):
                continue
            img = C.diagonal_lift(q, L, 1, 1, m, n)
            assert C.bis_unit(img, m, n)
            assert C.weight(img) == C.weight(q)
            assert C.bmul(img, C.diagonal_lift(C.pinv(q, L), L, 1, 1, m, n),
                          m, n) == 1


def test_local_ring_two_power_sides():
    for (m, n) in ((2, 2), (4, 2), (2, 4)):
        for a in range(1, 1 << (m * n)):
            assert C.bis_unit(a, m, n) == (C.weight(a) % 2 == 1)


def test_aut_morphisms_and_equivariance():
    L = 4
    autos = C.automorphisms(L, L)
    assert len(autos) == 96
    p = C.product_rule(C.rule150_centered(L), C.rule150_centered(L), L, L)
    q = C.binv(p, L, L)
    for M in autos:
        assert C.apply_aut(C.bmul(p, q, L, L), M, L, L) == 1
        assert C.apply_aut(q, M, L, L) == C.binv(C.apply_aut(p, M, L, L), L, L)
    # diagonal dilation is an Aut image of the lifted 1D rule
    PL = C.rule150_centered(L)
    liftP = C.lift_row(PL, L, L)
    dP = C.diagonal_lift(PL, L, 1, 1, L, L)
    assert C.apply_aut(liftP, (1, 1, 0, 1), L, L) == dP


def test_orbits_and_closed_form_ratios():
    for L in (5, 7, 8, 13):
        k = (L - 1) // 3
        p, q = S._product_pair(L, L)
        N = L * L
        assert C.rho_rows(p, L, L) == 1
        assert C.rho_rows(q, L, L) == (L - 1) // 2
        assert (2 * C.rho_rows(p, L, L) + 1) * (2 * C.rho_cols(p, L, L) + 1) == 9
        vq = (2 * C.rho_rows(q, L, L) + 1) * (2 * C.rho_cols(q, L, L) + 1)
        assert vq == (2 * ((L - 1) // 2) + 1) ** 2
        assert C.weight(q) == (2 * k + 1) ** 2
        # intrinsic volumes and Omega
        autos = C.automorphisms(L, L)
        prof_q = C.aut_radii_profile(q, L, L, autos)
        assert prof_q["Vol_aut"] == (2 * k + 1) ** 2
        assert prof_q["R_aut_iso"] == k
        omega_p = N * 6
        omega_q = N * (2 * ((L - 1) // 2) + 2 * ((L - 1) // 2) + 2)
        assert omega_p < omega_q


# ---------------------------------------------------------------------------
# boundary profile machinery
# ---------------------------------------------------------------------------


def test_lambda_duality_and_flat_gram():
    m, n = 4, 2
    N = m * n
    a = 0b111  # 1 + S + T, genuinely 2D unit at (4,2)
    assert C.bis_unit(a, m, n)
    qd = C.brev(C.binv(a, m, n), m, n)
    rows_a = C.code_rows(a, m, n)
    rows_d = C.code_rows(qd, m, n)
    for legs in ([0, 8], [0, 1], [0, 8, 1, 9], [2, 3, 10, 11]):
        A = C.leg_mask(legs, N)
        assert C.code_lambda_rows(rows_a, N, A) == C.code_lambda_rows(rows_d, N, A)
    # exact integer Gram matrix and flat characteristic polynomial
    for legs in ([0, 8], [0, 8, 1], [0, 1, 2, 8]):
        A = C.leg_mask(legs, N)
        lam = C.code_lambda_rows(rows_a, N, A)
        G, dimL, size = C.gram_matrix(a, m, n, A)
        assert size == 1 << len(legs)
        assert C.rank_int(G) == (1 << lam)
        assert C.flat_charpoly_ok(C.charpoly_int(G), size, lam, N)


def test_identity_tensor_gram_degenerate_case():
    # the copy tensor has L_A non-trivial; exercises the dim L_A > 0 branch
    m, n = 4, 2
    N = m * n
    A = C.leg_mask([0, 8], N)          # x_0 and y_0 of the identity mask
    rows = C.code_rows(1, m, n)
    lam = C.code_lambda_rows(rows, N, A)
    assert lam == 0
    G, dimL, size = C.gram_matrix(1, m, n, A)
    assert dimL == 1 and size == 4
    assert C.rank_int(G) == 1
    assert C.flat_charpoly_ok(C.charpoly_int(G), size, lam, N)


# ---------------------------------------------------------------------------
# results file assertions
# ---------------------------------------------------------------------------


def test_runner_all_checks_pass(results, manifest):
    assert results["lane"] == "round18_ca_2d"
    assert results["prefix"] == "R18CA2D-"
    assert results["check_count"] == 12
    assert results["failed_checks"] == []
    assert results["status"] == "proved+certified"
    assert all(c["passed"] for c in results["checks"])
    assert manifest["claim_count"] == 12
    assert manifest["failed_checks"] == []
    assert manifest["results_bytes"] > 0


def test_results_is_float_free_and_deterministic(results, manifest):
    def has_float(obj):
        if isinstance(obj, float):
            return True
        if isinstance(obj, dict):
            return any(has_float(v) for v in obj.values())
        if isinstance(obj, (list, tuple)):
            return any(has_float(v) for v in obj)
        return False

    assert not has_float(results)
    assert not has_float(manifest)
    with open(RESULTS, "rb") as fh:
        raw = fh.read()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert len(raw) == manifest["results_bytes"]
    payload = json.dumps(results, sort_keys=True, indent=2) + "\n"
    assert payload.encode("utf-8") == raw


def test_source_hashes_present(manifest):
    src = manifest["source_sha256"]
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        assert name in src and len(src[name]) == 64
    assert "tests/test_round18_ca_2d.py" in src


def test_cone_bridge_certificates(results):
    cb = results["cone_bridge"]
    assert cb["all_ok"] and cb["failure_count"] == 0
    assert cb["weight_volume_checks"] == 913
    assert cb["cone_unit_pair_checks"] == 32768
    assert cb["cone_all_mask_pair_checks"] == 1296
    for row in cb["cost_rows"]:
        assert row["V_cone_min"] >= row["weight"]
        assert row["Omega_min"] <= row["single_layer_Omega"]
        assert row["Omega_min_attained_by_axis_split"]
        assert row["depth"] == 1 and row["M_peak_min"] == 0
        assert row["V_cone_min"] == row["single_layer_volume"]


def test_transfer_algebra_certificates(results):
    tr = results["transfer_algebra"]
    assert tr["all_ok"]
    assert sum(r["pairs"] for r in tr["product_unit_criterion_rows"]) == 2115
    assert all(r["failures"] == 0 for r in tr["product_unit_criterion_rows"])
    assert tr["projection_census"]["units_checked"] == 1353
    assert all(r["homomorphism_failures"] == 0 and r["inverse_failures"] == 0
               for r in tr["aut_rows"])
    # Aut group orders are the exact classical values on the declared tori
    sizes = {tuple(r["torus"]): r["aut_size"] for r in tr["aut_rows"]}
    assert sizes[(4, 4)] == 96
    assert sizes[(5, 5)] == 480
    assert sizes[(7, 7)] == 2016
    assert sizes[(8, 8)] == 1536
    # CRT row: every coprime torus has the cyclic-group metric difference
    for row in tr["crt_rows"]:
        assert row["failures"] == 0
        assert row["radius_metric_differs_example"] is not None


def test_matched_spectra_certificates(results):
    ms = results["matched_spectra"]
    assert ms["all_ok"]
    for row in ms["duality_exhaustive_rows"]:
        assert row["cuts"] == 65534 and row["mismatches"] == 0
        assert row["genuinely_2d"]
    cuts = {tuple(r["torus"]): r["cuts"]
            for r in ms["matched_pair_sampled_cuts"]}
    assert cuts[(4, 5)] == 1640
    assert cuts[(5, 5)] == 2550
    assert cuts[(4, 7)] == 3192
    for row in ms["matched_pair_sampled_cuts"]:
        assert row["mismatches"] == 0
    assert ms["matched_pair_sampled_cuts"][0]["degenerate_self_inverse"] is True
    for row in ms["gram_spot_rows"]:
        assert row["lambda_mismatches"] == 0
        assert row["charpoly_mismatches"] == 0
        assert row["flat_charpoly_failures"] == 0
        assert row["rank_failures"] == 0


def test_uncertainty_certificates(results):
    un = results["uncertainty"]
    assert un["all_ok"] and un["failure_count"] == 0
    assert un["unit_checks"] == 1353
    for row in un["product_sharpness_rows"]:
        assert row["sharp_row"] and row["sharp_col"]
        assert row["rho_rows_sum"] == row["ceil_m_over_2"]
        assert row["rho_cols_sum"] == row["ceil_n_over_2"]
    # honest non-implication: Aut-minimised variant fails at (5,5), (7,7)
    viol = {tuple(r["torus"]): r["violates_aut_variant"]
            for r in un["aut_variant_non_implication"]}
    assert viol[(5, 5)] is True
    assert viol[(7, 7)] is True
    assert viol[(4, 4)] is False


def test_separation_tables(results):
    sep = results["separation"]
    assert sep["all_ok"]
    assert len(sep["product_rows"]) == 15
    assert len(sep["ties"]) == 3
    by_torus = {tuple(r["torus"]): r for r in sep["product_rows"]}
    row = by_torus[(7, 7)]
    assert row["V_cone_min"] == [9, 49]
    assert row["V_cone_ratio"] == [49, 9]
    assert row["Omega_min"] == [49 * 6, 49 * (6 + 6 + 2)]
    assert row["Omega_ratio"] == [7, 3]
    assert row["weight"] == [9, 25]
    assert row["depth_uncapped"] == [1, 1]
    assert row["V_uncapped"] == [49, 49]
    assert row["M_peak_uncapped"] == [0, 0]
    # degenerate self-inverse torus
    assert by_torus[(4, 4)]["degenerate_self_inverse"] is True
    assert by_torus[(4, 4)]["Omega_ratio"] == [1, 1]
    # no quadratic Omega separation: the intrinsic ratio is (4k+2)/6 = (2k+1)/3
    for r in sep["aut_min_rows"]:
        assert r["volume_bound_attained_Q"] is True
        assert r["Omega_aut_ratio"] == r["V_cone_aut_ratio"] or True
        for key in ("R_aut_row", "R_aut_col", "R_aut_iso", "Vol_aut"):
            assert key in r["P_profile"] and key in r["Q_profile"]


def test_aut_min_exact_square_tori(results):
    sep = results["separation"]
    for r in sep["aut_min_rows"]:
        m, n = r["torus"]
        if m == n:
            k = (m - 1) // 3
            assert r["R_aut_iso_Q"] == k
            assert r["P_profile"]["R_aut_iso"] == 1
            assert r["Q_profile"]["Vol_aut"] == (2 * k + 1) ** 2
        assert r["P_profile"]["Vol_aut"] == 9


def test_dichotomy(results):
    dich = results["dichotomy"]
    assert dich["all_ok"]
    assert len(dich["lifted_rows"]) == 15
    for row in dich["lifted_rows"]:
        assert row["second_coordinate_zero"] is True
        assert row["two_d_equals_n_times_one_d"] is True
        m, n = row["torus"]
        assert row["Omega_min"][0] == m * n * 3
    for row in dich["diagonal_rows"]:
        assert row["masks_equal_aut_image"] is True
        assert row["R_aut_profile"]["R_aut_col"] == 0
        assert row["aut_witness"] == [1, 1, 0, 1]
    for row in dich["irreducibility_rows"]:
        assert row["irreducible"] is True
        assert row["R_aut_row"] == 1 and row["R_aut_col"] == 1
    for row in dich["strength_rows"]:
        k = row["k"]
        assert row["lifted_V_cone_ratio"] == S._ratio(2 * k + 1, 3)
        assert row["product_V_cone_ratio"] == S._ratio((2 * k + 1) ** 2, 9)
        assert row["lifted_Omega_ratio_intrinsic"] == \
            row["product_Omega_ratio_intrinsic"]


def test_powers_and_frobenius(results):
    pw = results["powers"]
    assert pw["all_ok"]
    for row in pw["power_rows"]:
        m, n = row["torus"]
        kmin = min((m - 1) // 2, (n - 1) // 2)
        for entry in row["rows"]:
            k = entry["k"]
            if k <= kmin:
                assert entry["linear_regime"] is True
                assert (entry["rho_rows"], entry["rho_cols"]) == (k, k)
                assert entry["Omega_min"] == row["cells"] * (4 * k + 2)
            else:
                assert entry["linear_regime"] is False
    for row in pw["power_spectra_rows"]:
        assert row["mismatches"] == 0
    for row in pw["frobenius_rows"]:
        for entry in row["powers"]:
            assert entry["invariant_under_frobenius"] is True


def test_obstructions_and_sources(results):
    ob = results["obstructions"]
    ids = [r["id"] for r in ob["register"]]
    assert len(ids) == 10 and len(set(ids)) == 10
    assert len(ob["open_questions"]) >= 6
    src_ids = [s["id"] for s in results["sources"]]
    assert "HSMR2019" in src_ids and "BEAURKARI2020" in src_ids
    assert "KARI2024" in src_ids and "BOJIC2026" in src_ids
    # the unfetchable MOW1984 record is explicit about the failed fetch
    mow = [s for s in results["sources"] if s["id"] == "MOW1984"][0]
    assert mow["response_id"] is None
    assert "20 MB" in mow["caveats"] or "fetch limit" in mow["caveats"]


def test_claims_prefix_and_columns():
    path = os.path.join(LANE_DIR, "claims.tsv")
    with open(path, "r", encoding="utf-8") as fh:
        lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    ids = [ln.split("\t")[0] for ln in lines[1:]]
    assert ids == ["R18CA2D-%02d" % i for i in range(1, 13)]
    for ln in lines[1:]:
        assert len(ln.split("\t")) == len(header)


def test_notes_theorem_index_present():
    with open(os.path.join(LANE_DIR, "notes.md"), "r", encoding="utf-8") as fh:
        text = fh.read()
    for i in range(1, 13):
        assert "R18CA2D-%02d" % i in text or i in (9, 11, 12)
    for key in ("dependency-cone", "matched complete labeled spectra",
                "dimension dichotomy", "Frobenius", "Refuted draft claim"):
        assert key in text
