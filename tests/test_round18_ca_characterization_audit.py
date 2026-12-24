"""Tests for the round-18 independent audit lane of round18_ca_characterization.

Every assertion recomputes its fact with this lane's own core module; nothing
is imported from the audited lane.
"""

import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from experiments.round18_ca_characterization_audit import core as K  # noqa: E402
from experiments.round18_ca_characterization_audit import sections as S  # noqa: E402
from experiments.round18_ca_characterization_audit import run_all as R  # noqa: E402

RESULTS = os.path.join(ROOT, "experiments", "round18_ca_characterization_audit",
                       "data", "results.json")
MANIFEST = os.path.join(ROOT, "experiments",
                        "round18_ca_characterization_audit", "manifest.json")


def rule150(n):
    out = 0
    for e in (0, 1, (n - 1) % n):
        out ^= 1 << e
    return out


# --------------------------------------------------------------------------
# ring arithmetic and cyclic cost table
# --------------------------------------------------------------------------

def test_ring_inverse_and_dual():
    for n in (5, 7, 8):
        p = rule150(n)
        q = K.inv(p, n)
        assert q is not None
        assert K.mul(p, q, n) == 1
        assert K.tau(p, n) == q
        assert K.tau(q, n) == p


def test_cyclic_family_table():
    expected = {
        4: (1, 1), 5: (1, 1), 7: (1, 2), 8: (1, 2), 10: (1, 3),
        11: (1, 3), 13: (1, 4), 16: (1, 5), 32: (1, 10), 64: (1, 21),
    }
    for n, (rc_p, rc_q) in expected.items():
        p = rule150(n)
        q = K.inv(p, n)
        k = (n - 1) // 3
        assert K.wt(q) == 2 * k + 1
        assert (K.R_circ(p, n), K.R_circ(q, n)) == (rc_p, rc_q)
        assert (K.R_tw(p, n), K.R_tw(q, n)) == (rc_p, rc_q)
        assert n * (2 * K.R_circ(q, n) + 1) == n * (2 * k + 1)
        assert K.q_min_lin(p, n) == 4
        assert K.q_min_lin(q, n) == 1 << (2 * ((n - 1) // 2))
        assert K.q_circ_lin(q, n) == 1 << (2 * k)
        assert (p == q) == (n == 4)


def test_cyclic_edge_cases():
    # 3 | n: Rule-150 mask is not a unit
    for n in (3, 6, 9, 12, 15):
        assert K.inv(rule150(n), n) is None
    # n = 2: ring sum 1 ^ S ^ S = 1 is the identity, unlike naive OR
    assert rule150(2) == 1
    assert K.inv(1, 2) == 1
    assert K.R_circ(1, 2) == 0 and K.R_tw(1, 2) == 0 and K.rho(1, 2) == 0
    assert K.q_min_lin(1, 2) == 1
    naive = 1 | (1 << 1) | (1 << 1)
    assert naive == 3 and K.inv(naive, 2) is None
    # n = 4 self-inverse, n = 5 tie with decimation-orbit coincidence
    assert K.inv(rule150(4), 4) == rule150(4)
    p5, q5 = rule150(5), K.inv(rule150(5), 5)
    assert q5 in K.orbit(p5, 5)
    assert (K.R_circ(p5, 5), K.R_circ(q5, 5)) == (1, 1)
    assert (K.q_min_lin(p5, 5), K.q_min_lin(q5, 5)) == (4, 16)


def test_coordinate_order_census():
    units = 0
    for n in range(4, 9):
        for p in range(1, 1 << n):
            if K.inv(p, n) is None:
                continue
            units += 1
            assert K.wt(p) // 2 <= K.R_tw(p, n) <= K.R_circ(p, n) <= K.rho(p, n)
    assert units == 224


def test_dependency_radius_subadditivity_linear_and_nonlinear():
    for n in (4, 5, 6):
        for p in range(1 << n):
            for q in range(1 << n):
                assert K.rho(K.mul(p, q, n), n) <= K.rho(p, n) + K.rho(q, n)
    n = 6
    for tt1 in (0, 16, 64, 128, 255):
        for tt2 in range(0, 256, 7):
            tab = tuple(K.apply_r1(tt2, K.apply_r1(tt1, x, n), n)
                        for x in range(1 << n))
            assert K.dep_radius_map(tab, n) <= 2


# --------------------------------------------------------------------------
# matched-spectrum separation
# --------------------------------------------------------------------------

def test_lambda_equality_exhaustive_n5():
    n = 5
    p, q = rule150(5), K.inv(rule150(5), 5)
    full = (1 << (2 * n)) - 1
    for B in range(1, full):
        assert K.lam(p, n, B) == K.lam(q, n, B)


def test_pt_rank_equality_and_law_n5_sample():
    n = 5
    p, q = rule150(5), K.inv(rule150(5), 5)
    for B in (0b01111, 0b1111000000, 0b1010101010, 0b1111111110):
        r1 = K.pt_rank(p, n, B)
        r2 = K.pt_rank(q, n, B)
        assert r1 == r2
        assert r1 == 1 << (2 * K.lam(p, n, B))


def test_flat_gram_spectrum_exact():
    from fractions import Fraction
    n = 5
    p = rule150(n)
    B = 0b01111
    lam_v = K.lam(p, n, B)
    M = K.reduced_rho(p, n, B)
    dim = len(M)
    c = Fraction(1, 2 ** lam_v)
    for i in range(dim):
        for j in range(dim):
            assert sum(M[i][k] * M[k][j] for k in range(dim)) == c * M[i][j]
    assert K.dense_rank_frac(M) == 2 ** lam_v
    assert sum(M[i][i] for i in range(dim)) == 1


# --------------------------------------------------------------------------
# transducer memory
# --------------------------------------------------------------------------

def test_all_256_census():
    dist = {}
    for tt in range(256):
        q = K.q_reduced(tt, 0, 2)
        assert q == K.profile_classes(tt, 0, 2)
        dist[q] = dist.get(q, 0) + 1
    assert dist == {1: 4, 2: 12, 3: 96, 4: 144}
    ones = sorted(tt for tt in range(256) if K.q_reduced(tt, 0, 2) == 1)
    assert ones == [0, 85, 170, 255]


def test_counterexample_pairs_declared_vs_reduced_window():
    # NOR3 vs tt=6: dependency hull equals declared window, both nonlinear
    assert K.dep_set_of_tt(1, 2) == [0, 1, 2]
    assert K.dep_set_of_tt(6, 2) == [0, 1, 2]
    assert (K.q_reduced(1, 0, 2), K.q_reduced(6, 0, 2)) == (3, 4)
    # tt=3 vs tt=60: dependency hull is [0,1], so the reduced window ties at 2
    assert K.dep_set_of_tt(3, 2) == [0, 1]
    assert K.dep_set_of_tt(60, 2) == [0, 1]
    assert (K.q_reduced(3, 0, 2), K.q_reduced(60, 0, 2)) == (3, 4)
    nor2 = K.rule_tt([0, 1], lambda b: 1 if (b[0] == 0 and b[1] == 0) else 0)
    xor2 = K.rule_tt([0, 1], lambda b: b[0] ^ b[1])
    assert (K.q_reduced(nor2, 0, 1), K.q_reduced(xor2, 0, 1)) == (2, 2)
    # tt=60 is the linear rule x0 xor x1 (degree 1); tt=1 and tt=6 are not
    assert S._degree_gt_one(60, 2) is False
    assert S._degree_gt_one(1, 2) is True
    assert S._degree_gt_one(6, 2) is True


def test_all_width_families_small():
    for W in (1, 2, 3, 4):
        offs = list(range(W + 1))
        tt_and = K.rule_tt(offs, lambda b, W=W: b[W] ^ (1 if all(b[:W]) else 0))
        tt_or = K.rule_tt(offs, lambda b, W=W:
                          b[W] ^ (1 if all(1 - x for x in b[:W]) else 0))
        assert K.q_reduced(tt_and, 0, W) == W + 1
        assert K.q_reduced(tt_or, 0, W) == W + 1
        for theta in range(1, W + 2):
            tt = K.rule_tt(offs, lambda b, th=theta: sum(b) >= th)
            formula = (S._binom(W, theta - 2) + S._binom(W, theta - 1)
                       + S._binom(W, theta))
            assert K.q_reduced(tt, 0, W) == formula


def test_left_permutive_width_two():
    for gmask in range(16):
        def g(bits, gm=gmask):
            idx = 0
            for b in bits:
                idx = (idx << 1) | b
            return (gm >> idx) & 1
        tt = K.rule_tt([0, 1, 2], lambda b, g=g: b[0] ^ g(b[1:]))
        assert K.q_reduced(tt, 0, 2) == 4


# --------------------------------------------------------------------------
# algebraic characterization
# --------------------------------------------------------------------------

def test_tau_algebra_small():
    for n in (4, 5, 6):
        units = [p for p in range(1, 1 << n) if K.inv(p, n) is not None]
        for p in units:
            t = K.tau(p, n)
            assert K.tau(t, n) == p
            gp, gt = K.code_gens(p, n), K.code_gens(t, n)
            assert all(K.wt(a & b) % 2 == 0 for a in gt for b in gp)
            assert K.gf2_rank(gp) == K.gf2_rank(gt)
            if K.rev(p, n) == p:
                assert t == K.inv(p, n)
    p7, q7 = rule150(7), K.inv(rule150(7), 7)
    assert K.wt(p7) == 3 and K.wt(q7) == 5
    assert K.mul(K.tau(p7, 7), K.tau(p7, 7), 7) == K.mul(q7, q7, 7)


def test_graph_code_recovery():
    for n in (4, 5, 6):
        for p in range(1, 1 << n):
            if K.inv(p, n) is None:
                continue
            rebuilt = 0
            for i in range(n):
                ys = [g >> n for g in K.code_gens(p, n) if g & (1 << i)]
                assert len(ys) == 1
                for j in range(n):
                    if (ys[0] >> j) & 1:
                        rebuilt |= 1 << ((i - j) % n)
            assert rebuilt == p


def test_weight_and_slice_counterexamples():
    assert K.wt(19) == 3 and K.wt(7) == 3
    assert K.R_tw(19, 5) == K.R_tw(7, 5) == 1
    assert (K.R_circ(19, 5), K.R_circ(7, 5)) == (1, 2)
    assert (5 * (2 * 1 + 1), 5 * (2 * 2 + 1)) == (15, 25)
    # labeled cut-rank vector r_C: all singleton at n=4,5; labeled lambda not
    from collections import defaultdict, Counter
    for n, want in ((4, 8), (5, 15)):
        units = [p for p in range(1, 1 << n) if K.inv(p, n) is not None]
        full = (1 << (2 * n)) - 1
        lab_r = defaultdict(list)
        lab_lam = defaultdict(list)
        for p in units:
            lab_r[tuple(K.cut_rank(p, n, B) for B in range(1, full))].append(p)
            lab_lam[tuple(K.lam(p, n, B) for B in range(1, full))].append(p)
        assert len(lab_r) == want == len(units)
        if n == 4:
            # at n = 4 the labeled lambda vector is still all-singleton
            assert len(lab_lam) == 8 == len(units)
        else:
            # at n = 5 the labeled lambda vector collapses to 10 classes
            assert len(lab_lam) == 10 < len(units)


def test_dd_aut_and_vol_aut():
    for m, n, size in ((4, 4, 96), (4, 5, 8), (5, 5, 480), (4, 7, 12)):
        assert len(K.aut_2d(m, n)) == size
        supp = {(i, j) for i in K.sup(rule150(m), m)
                for j in K.sup(rule150(n), n)}
        assert K.vol_aut(supp, m, n) == len(supp)


# --------------------------------------------------------------------------
# integration and ledger
# --------------------------------------------------------------------------

def test_root_claims_schema_and_rows():
    integ = S.section_integration_audit()
    rc = integ["root_claims"]
    assert rc["columns_ok"] and rc["statuses_canonical"]
    assert rc["r18cach_rows"] == 9 and rc["owner_ok"] and rc["prefix_ok"]
    assert rc["ids_ok"] and rc["round_ok"] and not rc["empty_fields"]
    assert not rc["rows_malformed"]
    status = {r["id"]: r["root"] for r in rc["lane_to_root_status"]}
    assert status["R18CACH-06"] == "conjectural"
    assert status["R18CACH-08"] == "refuted"
    assert status["R18CACH-09"] == "independently reproduced"


def test_audited_manifest_hashes_and_counts():
    integ = S.section_integration_audit()
    assert integ["manifest"]["source_hash_mismatches"] == []
    assert integ["manifest"]["results_hash_ok"]
    assert integ["manifest"]["results_bytes_ok"]
    assert integ["manifest"]["checks_all_pass"]
    assert integ["manifest"]["check_count"] == 12
    assert integ["ledger_counts"] == {"laws": 8, "obstructions": 6, "open": 5}
    assert integ["ledger_ids"]["laws"] == ["D%d" % i for i in range(1, 9)]
    assert integ["ledger_ids"]["obstructions"] == ["O%d" % i for i in range(1, 7)]
    assert integ["ledger_ids"]["open"] == ["Q%d" % i for i in range(1, 6)]
    assert integ["counts_ok"]


def test_manuscript_coordinate_wording():
    integ = S.section_integration_audit()
    flags = integ["manuscript_flags"]
    # the manuscript states fixed-layout floor((n-1)/2) values for every n>=5
    assert flags["floor_n_minus_1_over_2_present"]
    assert flags["claim_for_every_n_ge_5"]
    # remediation: it now records the layout-minimized n=5 tie and cites R18CACH
    assert flags["n5_tie_mentioned_near_thm71"] is True
    assert flags["r18cach_cited"] is True
    assert flags["floor_n_minus_1_over_3_present"] is True
    rv = integ["remediation_verification"]
    assert rv["all_remediated"] is True
    assert rv["D01_counterexample_pair_and_census_reworded"] is True
    assert rv["D02_rule150_2_identity_fixed"] is True
    assert rv["D03_manuscript_coordinates_and_n5_tie"] is True
    # fixed-layout vs orbit-minimized values both hold numerically
    for n in (5, 7, 8, 11):
        p = rule150(n)
        q = K.inv(p, n)
        assert K.rho(q, n) == (n - 1) // 2
        assert K.ell(q, n) // 2 == (n - 1) // 2
        assert K.R_circ(q, n) == (n - 1) // 3
        assert K.q_min_lin(q, n) == 1 << (2 * ((n - 1) // 2))


def test_results_committed_and_manifest_consistent():
    assert os.path.exists(RESULTS) and os.path.exists(MANIFEST)
    res = json.load(open(RESULTS, encoding="utf-8"))
    man = json.load(open(MANIFEST, encoding="utf-8"))
    assert res["check_count"] == 12 and res["failed_checks"] == []
    assert all(c["passed"] for c in res["checks"])
    assert not R.has_float(res)
    assert man["results_sha256"] == __import__("hashlib").sha256(
        open(RESULTS, "rb").read()).hexdigest()
    labels = set(res["verdict_ledger"]["verdict_counts"])
    assert labels == {"confirmed", "qualified", "refuted", "open"}
    vids = {v["id"] for v in res["verdict_ledger"]["verdicts"]}
    for d in res["verdict_ledger"]["discrepancies"]:
        assert d["severity"] in ("info", "minor", "moderate", "major")
        assert d["remediation"].strip()
        assert set(d["verdict_ids"]) <= vids


def test_ast_discipline_of_own_modules():
    report = R.ast_discipline_report()
    assert all(r["ok"] for r in report)
    assert {r["file"] for r in report} == {
        "__init__.py", "core.py", "sections.py", "run_all.py"}
