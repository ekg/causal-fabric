"""Lane-local exact tests for round18_ca_nonlinear3 (R18CNL3-).

Run: python3 -m pytest -q tests/test_round18_ca_nonlinear3.py

All assertions are exact integer/GF(2) facts; no floating point, no sibling
imports.  Heavy certificates are read from the committed ``data/results.json``
and spot-recomputed from ``core``.
"""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round18_ca_nonlinear3 import core as C
from experiments.round18_ca_nonlinear3 import sections as S

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_ca_nonlinear3"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
TEST_PATH = ROOT / "tests" / "test_round18_ca_nonlinear3.py"


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# ledger / hygiene
# ---------------------------------------------------------------------------


def test_checks_all_pass(results):
    assert results["summary"]["check_count"] == 10
    assert results["summary"]["checks_passed"] == 10
    assert results["summary"]["all_checks_passed"] is True
    for cid, flags in results["checks"].items():
        assert all(flags.values()), (cid, flags)


def test_no_floats_and_canonical_json(results):
    assert S.walk_no_float(results) == []
    blob = json.dumps(results, sort_keys=True)
    assert json.dumps(json.loads(blob), sort_keys=True) == blob


def test_manifest_hashes(manifest, results):
    blob = RESULTS_PATH.read_bytes()
    assert manifest["results_sha256"] == hashlib.sha256(blob).hexdigest()
    assert manifest["results_bytes"] == len(blob)
    for rel, digest in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, rel
    assert manifest["prefix"] == "R18CNL3-"
    assert manifest["owner"] == "round18-ca-nonlinear3"
    assert manifest["claim_count"] == 8
    assert manifest["theorem_index"] == ["R18CNL3-%02d" % i for i in range(1, 9)]
    assert manifest["all_checks_passed"] is True


def test_claims_tsv_prefix_and_count():
    lines = (LANE_DIR / "claims.tsv").read_text(encoding="utf-8").splitlines()
    ids = [l.split("\t")[0] for l in lines if l.startswith("R18CNL3-")]
    assert ids == ["R18CNL3-%02d" % i for i in range(1, 9)]
    assert len(lines[0].split("\t")) == len(lines[1].split("\t")) == 9


def test_no_sibling_imports_static():
    for p in list(LANE_DIR.glob("*.py")):
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.round18"), (p.name, alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert not (mod.startswith("experiments.round18") and mod != "experiments.round18_ca_nonlinear3"), (p.name, mod)
                assert mod not in {"numpy", "scipy", "sympy", "random", "time"}


def test_no_float_literals_in_core():
    tree = ast.parse((LANE_DIR / "core.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant):
            assert not isinstance(node.value, float)


# ---------------------------------------------------------------------------
# exact core facts (recomputed, independent of results.json)
# ---------------------------------------------------------------------------


def test_eca_distribution_matches_committed_text():
    dist = {}
    for tab in range(256):
        q = C.q_min(C.ECA_OFFSETS, tab)["q_min"]
        dist[q] = dist.get(q, 0) + 1
    assert dist == {1: 6, 2: 22, 3: 88, 4: 140}


def test_left_permutive_eca_lists():
    offs = C.ECA_OFFSETS
    lp = [t for t in range(256) if C.left_permutive(offs, t)]
    assert len(lp) == 22
    full = [t for t in lp if C.dep_offsets(offs, t) == (-1, 0, 1)]
    # matches committed R18CM3-05 as text
    assert full == [30, 45, 75, 105, 120, 135, 150, 180, 210, 225]
    right_only = [t for t in range(256) if C.right_permutive(offs, t) and not C.left_permutive(offs, t)]
    assert right_only == [86, 89, 101, 106, 149, 154, 166, 169]
    for t in full:
        assert C.q_min(offs, t)["q_min"] == 4
    for t in right_only:
        assert C.q_min(offs, t)["q_min"] == 3


def test_delay_sequences_and_four_state_klein_orbit():
    offs = C.ECA_OFFSETS
    assert C.q_delay_vector(offs, 1, 3) == [3, 4, 6, 10]
    assert C.q_delay_vector(offs, 45, 3) == [4, 8, 16, 32]
    assert C.q_delay_vector(offs, 150, 3) == [4, 8, 16, 32]
    for r in (1, 127, 128, 254):
        assert C.q_min(offs, r)["q_min"] == 3
    ver = C.mn_verify(offs, 1, 1)
    assert ver["classes"] == 3 and ver["all_distinguished"] and ver["well_defined"]


def test_left_permutive_composition_law():
    offs = C.ECA_OFFSETS
    lp = [t for t in range(256) if C.left_permutive(offs, t)]
    for f in lp:
        df = C.dep_offsets(offs, f)
        for g in lp:
            dg = C.dep_offsets(offs, g)
            Fo, Ft = C.compose(offs, f, offs, g)
            dF = C.dep_offsets(Fo, Ft)
            assert dF[0] == df[0] + dg[0]
            assert dF[-1] == df[-1] + dg[-1]
            assert C.left_permutive(Fo, Ft)
            qF = C.q_min(Fo, Ft)["q_min"]
            assert qF == 1 << (max(0, df[-1] + dg[-1]) - (df[0] + dg[0]))
            qf = C.q_min(offs, f)["q_min"]
            qg = C.q_min(offs, g)["q_min"]
            defect = max(0, df[-1]) + max(0, dg[-1]) - max(0, df[-1] + dg[-1])
            assert qF * (1 << defect) == qf * qg


def test_strict_composition_defect_witness():
    offs = C.ECA_OFFSETS
    og = (-2, -1)
    tg = 0
    for x in range(4):
        tg |= (((x >> 0) & 1) ^ ((x >> 1) & 1)) << x
    Fo, Ft = C.compose(offs, 30, og, tg)
    dF = C.dep_offsets(Fo, Ft)
    assert C.left_permutive(Fo, Ft)
    assert dF[0] == -3 and dF[-1] == 0
    assert C.q_min(offs, 30)["q_min"] == 4
    assert C.q_min(og, tg)["q_min"] == 4
    assert C.q_min(Fo, Ft)["q_min"] == 8  # strictly below 16 = 4*4


def test_triangular_power_multiplicativity_spot():
    # b = 2, h = x1 AND x2 (table 0b1000), f(x)_i = x_i XOR h(x_{i+1}, x_{i+2})
    b = 2
    h = 0b1000
    f_offsets = tuple(range(b, -1, -1))
    f_table = 0
    for x in range(1 << (b + 1)):
        hv = 0
        for j in range(b):
            off = j + 1
            hv |= ((x >> (b - off)) & 1) << j
        val = ((x >> b) & 1) ^ ((h >> hv) & 1)
        f_table |= val << x
    assert C.left_permutive(f_offsets, f_table)
    for m in (1, 2, 3):
        Po, Pt = C.power(f_offsets, f_table, m)
        dP = C.dep_offsets(Po, Pt)
        assert dP[0] == 0 and dP[-1] == m * b
        assert C.q_min(Po, Pt)["q_min"] == 1 << (m * b)


def test_two_offset_theorem_and_counterexample():
    for a in (-3, -2, -1, 0, 1):
        for width in (1, 2, 3, 4):
            b = a + width
            if b < 0:
                continue
            offs = (b, a)
            for tab in range(16):
                if len(C.dep_offsets(offs, tab)) != 2:
                    continue
                assert C.q_min(offs, tab)["q_min"] == 1 << (b - a)
    offs = (-1, -2)
    and_tab = 0
    for x in range(4):
        and_tab |= ((x & 1) & ((x >> 1) & 1)) << x
    q = C.q_min(offs, and_tab)
    assert q["q_min"] == 3 and q["window_bound"] == 4
    assert C.mn_verify(offs, and_tab, 0)["all_distinguished"]


def test_dilation_theorem_values():
    # right-permutive-only family: y_i = x_{i+u} XOR phi(x_{i-u}, x_i)
    for u in (1, 2, 3):
        # phi = OR  -> 3^u
        o, t = S._dilated_right(u, 0b1110)
        assert C.dep_offsets(o, t) == (-u, 0, u)
        assert C.right_permutive(o, t)
        assert C.q_min(o, t)["q_min"] == 3 ** u
        # phi = XOR -> 4^u
        o, t = S._dilated_right(u, 0b0110)
        assert C.q_min(o, t)["q_min"] == 4 ** u
        # left-permutive family always 4^u
        o, t = S._dilated_left(u, 0b1110)
        assert C.left_permutive(o, t)
        assert C.q_min(o, t)["q_min"] == 4 ** u


def test_ring_conjugation_layout_values():
    offs = C.ECA_OFFSETS
    # n = 5, rule 30: orbit q_min by unit m
    expected = {1: 4, 2: 9, 3: 16, 4: 3}
    for m, q in expected.items():
        cell0 = C.conjugated_cell0_table(offs, 30, 5, m)
        dep = C.conjugated_dep_offsets(offs, 30, 5, m)
        loffs, ltab = C.induced_local_rule(cell0, dep, 5)
        assert C.q_min(loffs, ltab)["q_min"] == q
    # radius equals circ(m^{-1})
    for n in (5, 7):
        for m in range(1, n):
            cell0 = C.conjugated_cell0_table(offs, 30, n, m)
            dep = C.conjugated_dep_offsets(offs, 30, n, m)
            radius = max(C.circ_dist(e, n) for e in dep)
            assert radius == C.circ_dist(pow(m, -1, n), n)


def test_charpoly_and_gram_integers():
    assert C.charpoly_int([[2, 1], [1, 2]]) == [3, -4, 1]
    gram = C.graph_matrix(C.ECA_OFFSETS, 30, 4, (0,))
    assert all(isinstance(v, int) for row in gram for v in row)
    assert all(gram[i][j] == gram[j][i] for i in range(len(gram)) for j in range(len(gram)))


# ---------------------------------------------------------------------------
# certificate values in results.json
# ---------------------------------------------------------------------------


def test_composition_certificate_summary(results):
    comp = results["composition_certificate"]
    assert comp["rows"] == 484
    assert comp["all_ok"] is True and comp["failures"] == []
    assert comp["strict_pair_count"] == 64
    assert comp["strict_defect_histogram"] == {"1": 64}
    w = comp["strict_witness_non_eca"]
    assert w["q_composed"] == 8 and w["product"] == 16 and w["defect_exponent"] == 1


def test_triangular_certificate_summary(results):
    tri = results["triangular_power_certificate"]
    assert tri["all_ok"] is True and tri["failures"] == []
    assert tri["rows"] == 762


def test_two_offset_certificate_summary(results):
    two = results["two_offset_certificate"]
    assert two["b_nonneg_all_ok"] is True
    assert two["b_nonneg_rows"] == 170
    assert two["b_negative_rows"] == 30
    ce = two["counterexample_and_neg2_neg1"]
    assert ce["q_min"] == 3 and ce["window_bound"] == 4


def test_window4_classification_summary(results):
    w = results["window4_classification_certificate"]
    assert w["rules_total"] == 65536
    assert w["q_min_distribution"] == {
        "1": 8,
        "2": 32,
        "3": 176,
        "4": 1384,
        "5": 4176,
        "6": 11456,
        "7": 27584,
        "8": 20720,
    }
    assert sum(w["q_min_distribution"].values()) == 65536
    assert w["permutivity_in_min_offset_sufficiency"]["violation_count"] == 0
    assert w["attaining_window_bound_without_permutivity"] == 20760
    assert w["delay_check"]["monotonicity_violations"] == 0
    # all |D| = 2 rules attain the window bound
    assert w["attainment_by_dependency_size"]["2|attains"] == 60
    assert "2|below" not in w["attainment_by_dependency_size"]


def test_dilation_and_layout_certificates(results):
    dil = results["dilated_one_sided_certificate"]
    assert dil["all_ok"] is True and dil["failures"] == []
    assert dil["rows"] == 40
    assert all(s["ok"] for s in dil["spot_rows"])
    assert len(dil["phi_genuine_2var_tables"]) == 10
    lay = results["layout_conjugation_certificate"]
    assert lay["all_ok"] is True and lay["failures"] == []
    assert lay["rows"] == 100
    assert lay["orbit_q_min"]["n=5|rule=30"] == {"1": 4, "2": 9, "3": 16, "4": 3}


def test_obstruction_register_and_theorems(results):
    reg = results["obstruction_register"]
    assert [e["id"] for e in reg["entries"]] == ["O1", "O2", "O3", "O4", "O5", "O6"]
    assert len(reg["open_questions"]) == 6
    assert len(reg["non_claims"]) == 5
    assert [t["id"] for t in results["theorems"]] == ["R18CNL3-%02d" % i for i in range(1, 9)]
    statuses = {t["id"]: t["status"] for t in results["theorems"]}
    assert statuses["R18CNL3-02"] == "proved"
    assert statuses["R18CNL3-04"] == "proved"


def test_sources_and_quote_hashes(results):
    srcs = {s["id"]: s for s in results["sources"]}
    assert "LEVINE1992" in srcs and "MIHOV_SCHULZ2018" in srcs
    levine = srcs["LEVINE1992"]
    assert levine["url"] == "https://content.wolfram.com/sites/13/2018/02/06-2-5.pdf"
    assert "Complex Systems 6 (1992) 163-178" in levine["venue"]
    assert len(levine["quotes"]) == 4
    for q in levine["quotes"]:
        assert len(q["sha256_normalized"]) == 64
    assert results["provenance_sha256"], "lineage hashes recorded"
    for rel, digest in results["provenance_sha256"].items():
        assert (ROOT / rel).exists(), rel
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest
