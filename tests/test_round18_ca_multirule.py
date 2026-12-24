"""Exact assertions for the Round-18 Wave-13 lane `round18_ca_multirule`
(claim prefix ``R18CMR-``).

Lane-local pytest only: exact integer/bit-mask assertions on the computed
results and on the a-priori closed formulas (no floats, no sibling imports).
"""

import json
import os

import pytest

from experiments.round18_ca_multirule import core as C
from experiments.round18_ca_multirule import run_all as R
from experiments.round18_ca_multirule import sections as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANE_DIR = os.path.join(HERE, "experiments", "round18_ca_multirule")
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


def test_rule150_and_inverse_small():
    assert C.rule150(5) == 0b10011
    p = C.rule150(7)
    q = C.inverse(p, 7)
    assert q is not None and C.pmul(p, q, 7) == 1
    assert C.weight(q) == 5
    for n in (3, 6, 9, 12, 15):
        assert C.inverse(C.rule150(n), n) is None
    assert C.rule150(2) == 1
    assert C.rule150(3) == 0b111


def test_order_recurrence_values():
    vals = {4: 2, 5: 3, 7: 7, 8: 4, 10: 6, 11: 31, 13: 21, 14: 14,
            16: 8, 17: 15, 19: 511, 20: 12, 22: 62, 32: 16, 44: 124}
    for n, d in vals.items():
        assert C.order_p(n) == d
    # even recurrence d_{2^A m} = 2^A d_m (m>1), d_{2^A}=2^{A-1}
    assert C.order_p(14) == 2 * C.order_p(7)
    assert C.order_p(20) == 4 * C.order_p(5)
    assert C.order_p(22) == 2 * C.order_p(11)
    assert C.order_p(32) == 16 == 1 << 4


def test_trivial_intersection_small():
    for n in (4, 5, 7, 8, 10, 11, 13, 16):
        p = C.rule150(n)
        d = C.order_p(n)
        shifts = set(1 << s for s in range(n))
        x = 1
        first = None
        for k in range(1, d + 1):
            x = C.pmul(x, p, n)
            if x in shifts:
                first = (k, x)
                break
        assert first == (d, 1)


def test_word_metric_closed_form_selected():
    for n in (5, 7, 8, 11, 13):
        G = C.build_G(n)
        d = G["d"]
        assert G["all_ok"] and len(G["G"]) == n * d
        for s, j in ((0, 0), (1, 1), (2, min(2, d - 1)),
                     (n - 1, min(1, d - 1))):
            mask = C.pmul(1 << s, C.ppow(C.rule150(n), j, n), n)
            assert G["G"][mask] == j + min(s, n - s)
            assert G["canonical"][mask] == (s, j)
        assert max(G["G"].values()) == d - 1 + n // 2


def test_word_metric_bfs_matches_formula():
    for n in (5, 7, 8):
        bfs = C.bfs_word_metric(n)
        G = C.build_G(n)
        assert set(bfs.keys()) == set(G["G"].keys())
        for mask, dist in bfs.items():
            s, j = G["canonical"][mask]
            assert dist == j + min(s, n - s)
            assert dist >= C.rho(mask, n)


def test_tau_fixes_S_inverts_P_and_word_gap():
    for n in (5, 7, 8, 11, 13):
        assert C.tau(1 << 1, n) == 1 << 1
        p = C.rule150(n)
        q = C.inverse(p, n)
        assert C.tau(p, n) == q
        d = C.order_p(n)
        G = C.build_G(n)
        assert G["G"][p] == 1 and G["G"][q] == d - 1
        # n=11 witness p=S*P (mask 7), tau has maximal gap d-2=29
        if n == 11:
            sp = C.pmul(1 << 1, p, n)
            assert sp == 7 and G["G"][sp] == 2
            t = C.tau(sp, n)
            assert t == 1754 and G["G"][t] == 31
            assert G["G"][t] - G["G"][sp] == d - 2


def test_good_decimations_small():
    assert C.good_decimations(8, 4) == [1, 7]
    assert C.good_decimations(11, 31) == list(range(1, 11))
    assert C.good_decimations(17, 15) == [1, 2, 4, 8, 9, 13, 15, 16]
    assert C.good_decimations(19, 511) == list(range(1, 19))
    assert C.good_decimations(14, 14) == [1, 13]
    assert C.good_decimations(32, 16) == [1, 31]
    assert C.two_orbit_mod(17) == [1, 2, 4, 8, 9, 13, 15, 16]


def test_semigroup_bfs_small():
    r5 = C.semigroup_bfs(5)
    assert r5["size"] == 30 and r5["max_word"] == 4
    assert not r5["zero_reachable"]
    r8 = C.semigroup_bfs(8)
    assert r8["size"] == 112 and r8["max_word"] == 7
    assert r8["zero_reachable"]
    r11 = C.semigroup_bfs(11)
    assert r11["size"] == 682 and r11["max_word"] == 35
    r16 = C.semigroup_bfs(16)
    assert r16["size"] == 880 and r16["max_word"] == 16


def test_rule150_radius_closed_form_direct():
    for n in (5, 7, 8, 10, 11, 13, 14, 16, 17, 19, 23, 25, 32):
        p = C.rule150(n)
        q = C.inverse(p, n)
        assert C.R_circ(p, n) == 1
        assert C.R_tw(p, n) == 1
        assert C.R_circ(q, n) == (n - 1) // 3
        assert C.R_tw(q, n) == (n - 1) // 3


def test_intrinsic_census_witnesses_direct():
    # n=7 conflict witness mask 28: R_circ_G=2, D_circ=3
    G7 = C.build_G(7)
    prof = C.orbit_profile(28, 7, G7)
    ic = C.intrinsic_coordinates(prof)
    assert ic["R_circ_G"] == 2 and ic["D_circ"] == 3
    reach = [r for r in prof if r["reachable"]]
    assert not any(r["rho"] == 2 and r["D1"] == 3 for r in reach)
    # n=8 reachable-range witness mask 109: R_circ=2 < R_circ_G=3
    G8 = C.build_G(8)
    ic8 = C.intrinsic_coordinates(C.orbit_profile(109, 8, G8))
    assert ic8["R_circ"] == 2 and ic8["R_circ_G"] == 3
    # n=11 max word penalty witness mask 505, penalty 18
    G11 = C.build_G(11)
    ic11 = C.intrinsic_coordinates(C.orbit_profile(505, 11, G11))
    reach11 = [r for r in C.orbit_profile(505, 11, G11) if r["reachable"]]
    wp = min(r["D1"] for r in reach11 if r["rho"] == ic11["R_circ_G"])
    assert ic11["R_circ_G"] == 4 and ic11["D_circ"] == 7
    assert wp - ic11["D_circ"] == 18


# ---------------------------------------------------------------------------
# results.json / manifest integrity
# ---------------------------------------------------------------------------


def test_all_checks_pass(results):
    assert results["status"] == "proved"
    assert results["failed_checks"] == []
    assert results["check_count"] == 12
    assert all(c["passed"] for c in results["checks"])
    assert [c["id"] for c in results["checks"]] == [
        "C%02d" % i for i in range(1, 13)]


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
    assert manifest["prefix"] == "R18CMR-"
    assert manifest["base_commit"] == "ea9e198"
    for rel, h in manifest["source_sha256"].items():
        path = (os.path.join(HERE, rel) if rel.startswith("tests/")
                else os.path.join(LANE_DIR, rel))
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
        assert f[0].startswith("R18CMR-")
        assert f[7] == "round18-ca-multirule" and f[8] == "18"
        ids.append(f[0])
    assert ids == ["R18CMR-%02d" % i for i in range(1, 15)]


def test_discipline_scan(results):
    assert results["discipline_scan"]
    for row in results["discipline_scan"]:
        assert row["ok"], row
        assert row["float_literals"] == 0
        assert row["forbidden_imports"] == []
        assert row["sibling_imports"] == []


# ---------------------------------------------------------------------------
# section-level exact assertions
# ---------------------------------------------------------------------------


def test_order_and_intersection_rows(results):
    oi = results["order_intersection"]
    assert oi["all_ok"] and oi["failures"] == []
    assert oi["row_count"] == 28
    by_n = {r["n"]: r for r in oi["rows"]}
    for n in (4, 8, 16, 32, 20, 44, 43):
        assert by_n[n]["ok"] and by_n[n]["intersection_trivial"]
        assert by_n[n]["recurrence_ok"]
    assert by_n[4]["d"] == 2 and by_n[8]["d"] == 4
    assert by_n[32]["d"] == 16 and by_n[20]["d"] == 12
    assert by_n[19]["d"] == 511 and by_n[43]["d"] == 127


def test_word_metric_rows(results):
    wm = results["word_metric"]
    assert wm["all_ok"] and wm["failures"] == []
    by_n = {r["n"]: r for r in wm["rows"]}
    assert by_n[11]["d"] == 31 and by_n[11]["G_size"] == 341
    assert by_n[11]["max_D1_bfs"] == 35
    assert by_n[11]["max_abs_gap"] == 29
    assert by_n[7]["max_abs_gap"] == 5
    assert by_n[8]["max_abs_gap"] == 2
    for n in (6, 9, 12, 15):
        assert by_n[n]["d"] is None
        assert by_n[n]["G_size"] == n
        assert by_n[n]["shift_only_when_3_divides"]
        assert by_n[n]["mixed_reachability_pairs"] == 0
    for r in wm["rows"]:
        assert r["tau_preserves_G"] and r["gap_formula_ok"]
        assert r["max_abs_gap"] == 0 if r["d"] is None else (
            r["max_abs_gap"] == r["d"] - 2)


def test_decimation_rows(results):
    dec = results["decimation"]
    assert dec["all_ok"] and dec["image_invariance_ok"]
    assert dec["row_count"] == 28 and dec["image_invariance_rows"] == 56
    by_n = {r["n"]: r for r in dec["rows"]}
    assert by_n[8]["D_n"] == [1, 7]
    assert by_n[11]["D_n"] == list(range(1, 11))
    assert by_n[17]["D_n"] == [1, 2, 4, 8, 9, 13, 15, 16]
    assert by_n[19]["D_n"] == list(range(1, 19))
    assert by_n[32]["D_n"] == [1, 31]
    assert by_n[44]["D_n"] == [1, 43]


def test_semigroup_rows(results):
    semi = results["semigroup"]
    assert semi["all_ok"] and semi["failures"] == []
    assert semi["row_count"] == 15
    by_n = {r["n"]: r for r in semi["rows"]}
    expect_sizes = {2: 4, 3: 8, 4: 16, 5: 30, 6: 40, 7: 98, 8: 112,
                    9: 198, 10: 240, 11: 682, 12: 292, 13: 1092, 14: 784,
                    15: 1140, 16: 880}
    expect_max = {2: 2, 3: 2, 4: 3, 5: 4, 6: 4, 7: 9, 8: 7, 9: 11, 10: 10,
                  11: 35, 12: 9, 13: 26, 14: 20, 15: 22, 16: 16}
    for n in range(2, 17):
        assert by_n[n]["semigroup_size"] == expect_sizes[n]
        assert by_n[n]["max_word"] == expect_max[n]
        assert by_n[n]["unit_part_matches_G"]


def test_matched_pairs_and_lambda(results):
    mp = results["matched_pairs"]
    assert mp["all_ok"] and mp["failures"] == [] and mp["lambda_failures"] == []
    assert mp["lambda_total_mismatches"] == 0
    assert mp["lambda_total_cuts"] == 1022 + 3 * 16382
    by_n = {r["n"]: r for r in mp["rows"]}
    assert by_n[11]["max_gap"] == 29
    assert by_n[11]["max_gap_witness"]["p"] == 7
    assert by_n[11]["max_gap_witness"]["tau_p"] == 1754
    assert by_n[11]["rule150_pair_D1"] == [1, 30]
    assert by_n[7]["rule150_pair_D1"] == [1, 6]
    assert by_n[16]["rule150_pair_D1"] == [1, 7]
    assert by_n[4]["rule150_pair_D1"] == [1, 1]
    for r in mp["rows"]:
        assert r["gap_set_ok"] and r["max_gap_equals_d_minus_2"]


def test_rule150_radius_and_qn_tables(results):
    rt = results["rule150_tables"]
    assert rt["radius_all_ok"] and rt["radius_row_count"] == 22
    for r in rt["radius_rows"]:
        assert r["ok"] and r["R_circ_P"] == 1
        assert r["R_circ_Q"] == r["R_tw_Q"] == r["predicted"]
    assert rt["qn_all_ok"]
    qn = {r["n"]: r for r in rt["qn_rows"]}
    assert qn[7]["R_circ_G"] == 2 and qn[7]["D_circ"] == 3
    assert qn[7]["word_penalty_at_radius_optimal"] == 2
    assert qn[7]["radius_penalty_at_word_optimal"] == 1
    assert qn[7]["common_optimal_layout"] is False
    assert qn[8]["R_circ"] == 2 and qn[8]["R_circ_G"] == 3
    assert qn[11]["D_circ"] == 15 and qn[11]["word_penalty_at_radius_optimal"] == 12
    assert qn[13]["D_circ"] == 5 and qn[13]["common_optimal_layout"] is False
    assert qn[16]["R_circ"] == 5 and qn[16]["R_circ_G"] == 7
    assert qn[17]["R_circ_G"] == 7 and qn[17]["D_circ"] == 7
    assert qn[19]["R_circ"] == 6 and qn[19]["D_circ"] == 255
    assert qn[19]["word_penalty_at_radius_optimal"] == 224
    assert qn[19]["radius_penalty_at_word_optimal"] == 3
    assert qn[4]["R_circ"] == 1 and qn[5]["R_circ"] == 1


def test_dcirc_formula_rows(results):
    dcf = results["dcirc_formula"]
    assert dcf["all_ok"] and dcf["failures"] == []
    assert dcf["row_count"] == 28
    by_n = {r["n"]: r for r in dcf["rows"]}
    assert by_n[7]["D_circ_Q_actual"] == 3
    assert by_n[11]["D_circ_Q_actual"] == 15
    assert by_n[13]["D_circ_Q_actual"] == 5
    assert by_n[19]["D_circ_Q_actual"] == 255
    assert by_n[32]["D_circ_Q_actual"] == 15
    assert by_n[44]["D_circ_Q_actual"] == 123
    for r in dcf["rows"]:
        assert r["ok"]
        assert r["D_circ_Q_actual"] == r["D_circ_Q_predicted"]


def test_intrinsic_census_rows(results):
    cen = results["intrinsic_census"]
    assert cen["all_ok"] and cen["failures"] == []
    assert cen["row_count"] == 13
    by_n = {r["n"]: r for r in cen["rows"]}
    assert sum(r["unit_count"] for r in cen["rows"]) == 56712
    for r in cen["rows"]:
        assert all(v == 0 for v in r["chain_violations"].values())
    assert by_n[7]["conflict_count"] == 9
    assert by_n[7]["max_word_penalty"] == 3
    assert by_n[7]["max_radius_penalty"] == 1
    assert by_n[8]["R_circ_G_gt_R_circ_count"] == 2
    assert by_n[11]["conflict_count"] == 125
    assert by_n[11]["max_word_penalty"] == 18
    assert by_n[11]["conflict_witness"]["mask"] == 42
    assert by_n[13]["conflict_count"] == 81
    assert by_n[13]["max_word_penalty"] == 15
    assert by_n[14]["R_circ_G_gt_R_circ_count"] == 45
    assert by_n[14]["conflict_count"] == 9
    assert by_n[14]["max_word_penalty"] == 6
    assert by_n[16]["R_circ_G_gt_R_circ_count"] == 54
    assert by_n[6]["conflict_count"] == 0 and by_n[9]["conflict_count"] == 0
    assert by_n[15]["conflict_count"] == 0


def test_intrinsic_census_unit_counts(results):
    cen = {r["n"]: r for r in results["intrinsic_census"]["rows"]}
    assert cen[4]["unit_count"] == 8
    assert cen[5]["unit_count"] == 15
    assert cen[6]["unit_count"] == 24
    assert cen[7]["unit_count"] == 49
    assert cen[8]["unit_count"] == 128
    assert cen[11]["unit_count"] == 1023
    assert cen[13]["unit_count"] == 4095
    assert cen[16]["unit_count"] == 32768


def test_obstruction_register(results):
    obs = results["obstructions"]
    ids = [o["id"] for o in obs["register"]]
    assert ids == ["O1", "O2", "O3", "O4", "O5", "O6", "O7", "O8"]
    assert len(obs["open_questions"]) == 6
    assert results["conventions"]["caps"] == S.CAPS
    assert R.PREFIX == "R18CMR-"
    assert results["startup_web_search"]["search_response_ids"] == [
        "my10xucurl72so", "my10xo5h08gz0o"]
    assert results["startup_web_search"]["fetch_response_ids"] == [
        "my10xzmo8yyqta", "my10xxhdjppula"]
