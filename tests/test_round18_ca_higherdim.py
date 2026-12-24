"""Exact assertions for the Round-18 lane `round18_ca_higherdim` (R18CAHD-).

Lane-local pytest only: exact integer assertions on the computed results and on
a-priori closed formulas (no floats, no sibling-lane imports).  Every test is a
fast bounded exact check (the whole file runs in a few seconds).
"""

import hashlib
import json
import os
from math import gcd

import pytest

from experiments.round18_ca_higherdim import core as C
from experiments.round18_ca_higherdim import sections as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANE_DIR = os.path.join(HERE, "experiments", "round18_ca_higherdim")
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
# core d-dimensional algebra
# ---------------------------------------------------------------------------


def test_indexing_roundtrip_and_2d_agreement():
    for sides in ((2, 2, 2), (2, 3, 4), (4, 5), (2, 2, 5)):
        st = C.strides_of(sides)
        assert st[-1] == 1
        cs = C.all_coords(sides)
        assert len(cs) == C.ncells(sides)
        for k, c in enumerate(cs):
            assert C.flat(c, sides) == k
    # d = 2 must agree with the 2D convention flat = i*n + j
    sides = (4, 5)
    for i in range(4):
        for j in range(5):
            assert C.flat((i, j), sides) == i * 5 + j


def test_ring_arithmetic_basic():
    sides = (4, 5)
    # unit: 1; x * x^{-1} = 1 for every single cell
    for k in range(C.ncells(sides)):
        x = 1 << k
        assert C.dmul(x, C.dinv(x, sides), sides) == 1
    # associativity on a small declared sample
    a, b, c = 3, 5, 9
    assert C.dmul(C.dmul(a, b, sides), c, sides) == C.dmul(
        a, C.dmul(b, c, sides), sides)
    # reversal is an anti-involution: rev(a*b) = rev(a)*rev(b)
    assert C.drev(C.dmul(a, b, sides), sides) == C.dmul(
        C.drev(a, sides), C.drev(b, sides), sides)


def test_rule150_inverses_1d():
    for n in (4, 5, 7, 8, 10, 11):
        p = C.rule150_centered(n)
        q = C.pinv(p, n)
        assert q is not None and C.pmul(p, q, n) == 1
        k = (n - 1) // 3
        assert C.weight(q) == 2 * k + 1
        assert C.rho_axis(p, (n,), 0) == 1
        assert C.rho_axis(q, (n,), 0) == (n - 1) // 2
    for n in (3, 6, 9, 12):
        assert C.pinv(C.rule150_centered(n), n) is None


def test_product_rule_transfer_and_radii_d3():
    for sides in ((4, 4, 5), (5, 5, 5), (4, 5, 7)):
        d = len(sides)
        P = [C.rule150_centered(n) for n in sides]
        Q = [C.pinv(P[i], sides[i]) for i in range(d)]
        p = C.product_rule(P, sides)
        q = C.product_rule(Q, sides)
        assert C.dis_unit(p, sides)
        assert C.dmul(p, q, sides) == 1
        assert C.dinv(p, sides) == q
        assert C.weight(p) == 3 ** d
        exp_q = 1
        for n in sides:
            exp_q *= 2 * ((n - 1) // 3) + 1
        assert C.weight(q) == exp_q
        assert C.rhos(p, sides) == (1,) * d
        assert C.rhos(q, sides) == tuple((n - 1) // 2 for n in sides)
        assert len(C.support(p)) == 3 ** d


def test_box_volume_and_layer_bounds():
    for d in (2, 3, 4):
        for r in C._tuples(range(3), d):
            vol = C.box_radius_volume(r)
            prod = 1
            for x in r:
                prod *= 2 * x + 1
            assert vol == prod
            # pairwise expansion lower bound: vol >= 1 + 2 sum r + 4 C(c, 2)
            c = C.positive_radius_count(r)
            assert vol >= 1 + 2 * sum(r) + 4 * (c * (c - 1) // 2)
            assert vol >= C.volume_lower_bound(r)
            if C.positive_radius_count(r):
                assert C.volume_lower_bound(r) >= 1 + 2 * sum(r)
                if all(x >= 1 for x in r):
                    assert vol > 2 * sum(r) + d


def test_layered_min_cost_equals_closed_form():
    # Omega_min/N = 2 sum r_i + k(r_i) on small grids (exact DP)
    for rmax in ((3, 3), (2, 2, 2)):
        f = S._layer_min_cost(rmax)
        for r in C._tuples(range(rmax[0] + 1), len(rmax)):
            assert f[r][0] == C.volume_lower_bound(r)
            assert len(f[r][1]) == C.positive_radius_count(r)


def test_automorphisms_well_defined_and_bijective():
    for sides, order in (((2, 2, 2), 168), ((2, 2, 4), 192),
                         ((2, 3, 3), 48), ((2, 2, 5), 24)):
        autos = C.automorphisms(sides)
        assert len(autos) == order
        d = len(sides)
        # every image satisfies n_j g_j = 0
        for phi in autos:
            for j in range(d):
                for t in range(d):
                    assert (sides[j] * phi[j][t]) % sides[t] == 0
            # the induced map on cells is a bijection
            imgs = [C.flat(tuple(
                sum(c[j] * phi[j][t2] for j in range(d)) % sides[t2]
                for t2 in range(d)), sides)
                for c in C.all_coords(sides)]
            assert sorted(imgs) == list(range(C.ncells(sides)))


def test_aut_equivariance_and_unit_preservation():
    sides = (2, 2, 4)
    autos = C.automorphisms(sides)
    a = 1 << 1
    ai = C.dinv(a, sides)
    for phi in autos[:24]:
        img = C.apply_aut(a, phi, sides)
        assert C.dis_unit(img, sides)
        assert C.apply_aut(ai, phi, sides) == C.dinv(img, sides)
        assert C.weight(C.apply_aut(3, phi, sides)) == C.weight(3)


def test_local_ring_unit_criterion():
    sides = (2, 2, 2)
    for a in range(1, 256):
        assert C.dis_unit(a, sides) == (C.weight(a) % 2 == 1)
    # every unit is an involution on Z_2^3 (the ring is GF(2)[x,y,z]/(x^2,y^2,z^2))
    for a in range(1, 256):
        if C.dis_unit(a, sides):
            assert C.dinv(a, sides) == a


def test_code_duality_subspace_at_n8():
    sides = (2, 2, 2)
    N = 8
    for a in (1, 3, 11, 13, 21, 255):
        if not C.dis_unit(a, sides):
            continue
        ai = C.dinv(a, sides)
        assert S._dual_subspace(C.code_rows(a, sides), 2 * N) == S._subspace_of(
            C.code_rows(ai, sides), 2 * N)


def test_lambda_duality_on_sampled_cuts():
    sides = (2, 2, 5)
    N = 20
    a = 13
    ai = C.dinv(a, sides)
    assert C.drev(a, sides) == a and ai != a
    rp = C.code_rows(a, sides)
    rq = C.code_rows(ai, sides)
    for A in C.small_side_reps(N, 2)[:120]:
        assert C.code_lambda_rows(rp, N, A) == C.code_lambda_rows(rq, N, A)


def test_flat_gram_charpoly_small():
    sides = (2, 2, 2)
    N = 8
    a = 11
    code = C.code_rows(a, sides)
    for A in C.small_side_reps(N, 2)[:12]:
        G, dimL, size = C.gram_matrix(a, sides, A)
        lam = C.code_lambda_rows(code, N, A)
        assert C.flat_charpoly_ok(C.charpoly_int(G), size, lam, N)
        assert dimL == N - C.code_rank_rows(code, ((1 << (2 * N)) - 1) ^ A)


def test_axis_layers_compose_to_product_rule():
    sides = (4, 5, 5)
    d = len(sides)
    P = [C.rule150_centered(n) for n in sides]
    p = C.product_rule(P, sides)
    acc = 1
    for t in range(d):
        layer = C.axis_layer_rule(P[t], t, d, sides)
        assert C.rhos(layer, sides) == tuple(
            1 if i == t else 0 for i in range(d))
        acc = C.dmul(acc, layer, sides)
    assert acc == p
    rp = C.rhos(p, sides)
    n_cells = C.ncells(sides)
    omega_box = n_cells * C.box_radius_volume(rp)
    omega_axis = n_cells * (2 * sum(rp) + d)
    assert omega_box > omega_axis == n_cells * C.volume_lower_bound(rp)


# ---------------------------------------------------------------------------
# runner results, manifest and discipline
# ---------------------------------------------------------------------------


def test_runner_all_checks_pass(results, manifest):
    assert results["failed_checks"] == []
    assert results["check_count"] == 12
    assert all(c["passed"] for c in results["checks"])
    assert manifest["failed_checks"] == []
    assert manifest["check_count"] == results["check_count"]


def test_results_is_float_free_and_deterministic(results, manifest):
    def scan(obj):
        if isinstance(obj, float):
            return False
        if isinstance(obj, dict):
            return all(scan(v) for v in obj.values())
        if isinstance(obj, (list, tuple)):
            return all(scan(v) for v in obj)
        return True

    assert scan(results)
    payload = json.dumps(results, sort_keys=True, indent=2) + "\n"
    assert hashlib.sha256(payload.encode("utf-8")).hexdigest() \
        == manifest["results_sha256"]
    assert len(payload.encode("utf-8")) == manifest["results_bytes"]


def test_source_hashes_present(manifest):
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        path = os.path.join(LANE_DIR, name)
        assert os.path.exists(path)
        with open(path, "rb") as fh:
            assert hashlib.sha256(fh.read()).hexdigest() \
                == manifest["source_sha256"][name]
    test_name = "tests/test_round18_ca_higherdim.py"
    assert test_name in manifest["source_sha256"]


def test_cone_bridge_certificates(results):
    cone = results["cone_bridge"]
    assert cone["failure_count"] == 0 and cone["all_ok"]
    assert cone["weight_volume_checks"] > 4000
    assert cone["box_subadditivity_checks"] > 100
    assert cone["linear_box_composition_equalities"] \
        < cone["linear_box_composition_checks"]     # XOR cancellations recorded
    assert len(cone["layer_compositions"]) == 5
    assert all(r["dep_contained"] for r in cone["layer_compositions"])
    assert all(r["Omega"] == r["N"] * r["Vol"]
               for r in cone["layer_compositions"])


def test_transfer_algebra_certificates(results):
    tr = results["transfer_algebra"]
    assert tr["failure_count"] == 0
    orders = {tuple(r["sides"]): r["aut_order"] for r in tr["aut_rows"]}
    assert orders[(2, 2, 2)] == 168
    assert orders[(2, 2, 4)] == 192
    assert orders[(2, 3, 3)] == 48
    assert all(r["mismatches"] == 0 for r in tr["local_ring_rows"])
    assert len(tr["crt_rows"]) == 3
    assert all(r["psi_bijection"] for r in tr["crt_rows"])
    assert sum(r["triples_tested"]
               for r in tr["product_unit_criterion_rows"]) == 1216


def test_matched_spectra_certificates(results):
    ms = results["matched_spectra"]
    assert ms["failure_count"] == 0
    ex = ms["duality_exhaustive"]
    assert ex["cuts_checked"] == 65534 and ex["lambda_mismatches"] == 0
    assert ex["units"] == 128 and ex["all_units_involutions"]
    assert ex["subspace_duality_all_units"]
    pairs = ms["matched_pair_rows"]
    assert len(pairs) == 2
    assert all(r["lambda_mismatches"] == 0 for r in pairs)
    assert all(not r["P_equals_Pinv"] for r in pairs)
    assert all(r["symmetric"] for r in pairs)
    assert ms["gram_spot_rows"]
    assert all(r["flat_charpoly_ok"] for r in ms["gram_spot_rows"])


def test_intrinsic_volume_certificates(results):
    iv = results["intrinsic_volume"]
    assert iv["failure_count"] == 0
    assert iv["masks_checked"] > 300
    assert iv["tight_rows"] >= 1
    assert iv["layout_non_decomposable_rows"] >= 1
    assert all(r["Vol_aut"] >= r["weight"] for r in iv["rows"])


def test_axis_factorization_certificates(results):
    af = results["axis_factorization"]
    assert af["failure_count"] == 0
    grid = {r["d"]: r for r in af["layer_volume_grid"]}
    for d in (2, 3, 4):
        assert grid[d]["layered_min_matches_bound"] == grid[d]["vectors_tested"]
        assert grid[d]["box_strictly_above_axis_split"] \
            == grid[d]["all_positive_vectors"]
    for row in af["comparison_rows"]:
        assert row["Omega_box_layer_p"] > row["Omega_axis_layers_p"]
        assert row["Omega_axis_layers_p"] == row["Omega_min_p"]


def test_separation_and_powers(results):
    sp = results["separation"]
    assert sp["failure_count"] == 0
    assert sp["non_degenerate_rows"] == 11 and sp["tie_count"] == 1
    for row in sp["product_rows"]:
        assert row["weight_p"] == 27 and row["V_cone_p"] == 27
        assert row["V_st"] == row["N"] and row["M_peak"] == 0
        assert row["tau_p"] == 3 and row["tau_q"] == 3
        if not row["degenerate_self_inverse"]:
            assert row["V_cone_q"] > row["V_cone_p"]
            assert row["Omega_min_q"] > row["Omega_min_p"]
    po = results["powers"]
    assert po["failure_count"] == 0
    assert all(r["lambda_mismatches"] == 0 for r in po["power_spectra_rows"])
    assert all(r["decimation_equals_aut_image"] for r in po["frobenius_rows"])


def test_obstructions_and_sources(results):
    ob = results["obstructions"]
    assert ob["register_count"] == 10
    assert ob["open_count"] == 7
    src = results["sources"]
    assert any(s["id"] == "BEAURKARI2020" for s in src)
    assert all(d["ok"] for d in results["discipline_scan"])
    assert results["conventions"]["no_floats_no_rng_no_clock_no_sibling_import"]


def test_claims_prefix_and_columns():
    path = os.path.join(LANE_DIR, "claims.tsv")
    with open(path, "r", encoding="utf-8") as fh:
        lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
    header = lines[0].split("\t")
    assert header == ["id", "claim", "status", "evidence", "source",
                      "assumptions", "strongest_objection", "owner", "round"]
    ids = []
    canonical = {"proved", "independently reproduced", "conjectural",
                 "refuted", "attested"}
    for ln in lines[1:]:
        parts = ln.split("\t")
        assert len(parts) == 9
        assert parts[0].startswith("R18CAHD-")
        assert parts[2] in canonical
        ids.append(parts[0])
    assert ids == ["R18CAHD-%02d" % i for i in range(1, 13)]


def test_notes_theorem_index_present():
    with open(os.path.join(LANE_DIR, "notes.md"), "r",
              encoding="utf-8") as fh:
        text = fh.read()
    for i in range(1, 13):
        assert ("R18CAHD-%02d" % i) in text
    assert "R18CA2D" in text
