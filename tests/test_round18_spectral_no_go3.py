"""Lane-local tests for ``round18_spectral_no_go3``.

Run only this file:
    python3 -m pytest -q tests/test_round18_spectral_no_go3.py
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

import pytest

from experiments.round18_spectral_no_go3 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_spectral_no_go3"
RESULTS = LANE_DIR / "data" / "results.json"
MANIFEST = LANE_DIR / "manifest.json"
CLAIMS = LANE_DIR / "claims.tsv"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def _has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_committed_results_and_manifest():
    res = load_results()
    man = load_manifest()
    assert res["lane"] == sections.LANE == "round18_spectral_no_go3"
    assert res["owner"] == sections.OWNER == "round18-spectral-no-go3"
    assert res["prefix"] == sections.PREFIX == "R18SNG3-"
    assert res["round"] == 18
    assert res["base_commit"] == sections.BASE_COMMIT
    assert res["check_count"] == len(res["checks"]) == 11
    assert res["failed_checks"] == []
    assert all(c["ok"] for c in res["checks"])
    assert len({c["id"] for c in res["checks"]}) == 11
    assert man["results_sha256"] == sha256_file(RESULTS)
    assert man["results_bytes"] == RESULTS.stat().st_size
    assert man["check_count"] == res["check_count"]
    assert man["failed_checks"] == []
    assert man["lane"] == sections.LANE
    assert man["owner"] == sections.OWNER
    assert man["prefix"] == sections.PREFIX
    assert man["round"] == 18
    assert man["base_commit"] == sections.BASE_COMMIT
    with CLAIMS.open(encoding="utf-8") as fh:
        n_claims = sum(1 for line in fh if line.strip()) - 1
    assert man["claim_count"] == n_claims == 11
    assert man["claim_prefix_ok"] is True
    assert all(cid.startswith("R18SNG3-") for cid in res["claim_ids"])
    assert _has_float(res) is False
    assert res["startup_web_search"]["search_response_ids"]
    assert res["startup_web_search"]["fetch_response_ids"]


def test_claims_schema():
    with CLAIMS.open(encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        rows = list(reader)
        cols = reader.fieldnames or []
    assert cols == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    assert len(rows) == 11
    allowed = {"proved", "independently reproduced", "conjectural", "refuted", "open", "conditional"}
    for i, row in enumerate(rows, start=1):
        assert row["id"] == "R18SNG3-%02d" % i
        assert row["status"] in allowed
        assert row["owner"] == sections.OWNER
        assert row["round"] == "18"
        for key in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert row[key].strip()


def test_manifest_owned_and_cited_hashes():
    man = load_manifest()
    for rel, digest in man["owned_source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert digest == sha256_file(p), rel
    for rel, digest in man["cited_text_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert digest == sha256_file(p), rel


def test_static_hygiene_and_no_float_literals():
    hygiene = run_all.build_hygiene()
    assert hygiene["all_ok"] is True
    assert len(hygiene["modules"]) == 5
    for m in hygiene["modules"]:
        assert m["ok"] is True, m
        assert m["forbidden_imports"] == []
        assert m["float_or_complex_literals"] == []
        assert m["sibling_lane_import_hits"] == []
    for rel in (
        "experiments/round18_spectral_no_go3/core.py",
        "experiments/round18_spectral_no_go3/sections.py",
        "experiments/round18_spectral_no_go3/run_all.py",
        "tests/test_round18_spectral_no_go3.py",
    ):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), (rel, node.value)


def test_four_party_catalogue_profiles_live():
    recs = core.group_records()
    masks = [1, 3, 5, 7, 9, 11, 13]
    profiles = {}
    for name, rec in recs.items():
        assert rec["cocycle_valid"]
        prof = core.profile(rec["terms"], rec["dims"], masks)
        profiles[name] = prof
        d = rec["d"]
        assert core.profile_ranks(prof) == [d, d, d * d, d, d * d, d, d]
        assert all(p["flat"] for p in prof)
    assert core.profiles_equal(profiles["T_F2_2_triv"], profiles["T_F2_2_pauli"])
    assert core.profiles_equal(profiles["T_F2_2_triv"], profiles["T_F2_2_alt"])
    assert core.profiles_equal(profiles["T_F2_3_triv"], profiles["T_F2_3_k1"])


def test_diagonal_cocycle_blindness_spot():
    recs = core.group_records()
    masks = [1, 3, 5, 7, 9, 11, 13]
    # Full 16-filter d=8 grid exact check in live test (fast).
    p = core.diagonal_filter_grid_profiles(recs["T_F2_3_triv"], masks)
    q = core.diagonal_filter_grid_profiles(recs["T_F2_3_k1"], masks)
    assert len(p) == 16
    assert all(core.profiles_equal(a[1], b[1]) for a, b in zip(p, q))


def test_three_party_polytope_separator_live():
    w = [F(-1), F(-1), F(-1)]
    ghz, _ = core.support_functional(core.KRONECKER_2x2x2_VERTICES, w)
    wv, _ = core.support_functional(core.W_2x2x2_VERTICES, w)
    assert ghz == F(-3, 2)
    assert wv == F(-2)
    assert ghz - wv == F(1, 2)
    assert len(core.KRONECKER_2x2x2_VERTICES) == 5
    assert len(core.W_2x2x2_VERTICES) == 4


def test_operator_invariant_exact_values_live():
    def mat(rows):
        return [[F(x) for x in r] for r in rows]

    def E(i, j):
        return mat([[1 if (r == i and c == j) else 0 for c in range(2)] for r in range(2)])

    W_row = [E(0, 0), E(0, 1)]
    W_col = [E(0, 0), E(1, 0)]
    W_prod = [run_all._kron_mat(A, B) for A in W_row for B in W_col]
    assert core.stab_dim(W_row) == 7
    assert core.stab_dim(W_col) == 7
    assert core.stab_dim(W_prod) == 24
    assert core.maxrank_exact_simple(W_prod)["value"] == 2
    for r in range(1, 5):
        diag = [mat([[1 if i == j == k else 0 for j in range(r)] for i in range(r)])
                for k in range(r)]
        assert core.stab_dim(diag) == 2 * r
    recs = core.group_records()
    B = core.slice_space(recs["T_F2_2_triv"]["terms"], recs["T_F2_2_triv"]["dims"],
                         [0], [1], [2, 3])
    Bp = core.slice_space(recs["T_F2_2_pauli"]["terms"], recs["T_F2_2_pauli"]["dims"],
                          [0], [1], [2, 3])
    assert core.stab_dim(B) == 8
    assert core.stab_dim(Bp) == 11
    # exact slice determinant identities
    Dtriv = {(0, 0, 0, 0): F(1)}
    for s in range(4):
        lin = {}
        for c in range(4):
            e = [0] * 4
            e[c] = 1
            lin[tuple(e)] = F(1) if bin(s & c).count("1") % 2 == 0 else F(-1)
        Dtriv = core.poly_mul(Dtriv, lin, 4)
    assert core.poly_equals(core.poly_det_vars(B), Dtriv)
    q = {(2, 0, 0, 0): F(1), (0, 2, 0, 0): F(-1),
         (0, 0, 2, 0): F(-1), (0, 0, 0, 2): F(1)}
    q2 = core.poly_pow(q, 2, 4)
    assert core.poly_equals(core.poly_det_vars(Bp), {k: -v for k, v in q2.items()})
    # alternating contraction and domain failures
    assert core.alternating_contraction_diagonal_4party_scaled([1, 1, 0, 0]) == 0
    assert core.alternating_contraction_diagonal_4party_scaled([1, 1, 1, 1]) == 24
    assert core.alternating_contraction_diagonal_4party_scaled([2, 1, 1, 1]) == 48
    prof2 = core.profile(core.unit_tensor(4, 2), (2, 2, 2, 2), [1, 3, 5, 7, 9, 11, 13])
    assert prof2[4]["rank"] == 2  # crossing mask 5 rank < 4
    assert core.lp_cycle_histogram(recs["T_F2_2_triv"]["table"]) == [(2, 6)]
    assert core.lp_cycle_histogram(recs["T_C4_triv"]["table"]) == [(2, 2), (4, 4)]


def test_dual_antimonotone_and_stab_monotone_live():
    T = {(0, 0, 0): F(1), (1, 1, 0): F(1)}
    S = {(1, 1, 0): F(1)}
    BT = core.slice_space(T, (2, 2, 2), [1], [2], [0])
    BS = core.slice_space(S, (2, 2, 2), [1], [2], [0])
    pT = core.dual_space_basis(BT)
    pS = core.dual_space_basis(BS)
    assert core.maxrank_search(pT)[0] == 1
    assert core.maxrank_search(pS)[0] == 2
    T2 = {(0, 0, 0): F(1), (1, 1, 1): F(1)}
    S2 = core.apply_local_map(T2, (2, 2, 2), 0, [[1, 0], [0, 0]])
    assert core.stab_dim(core.slice_space(T2, (2, 2, 2), [0], [1], [2])) == 4
    assert core.stab_dim(core.slice_space(S2, (2, 2, 2), [0], [1], [2])) == 6


def test_ambient_sandwich_certificate_live():
    recs = core.group_records()
    table = recs["T_F2_2_triv"]["table"]
    ach = core.discover_achievable_vertex_tuples(table, 4)
    assert (2, 2, 2, 2) in ach
    assert (4, 4, 4, 4) in ach
    w = [(-1, 0, 0, 0)] * 4
    res = core.certificate_blind_weight(table, 4, w, ach)
    assert res["certified_blind"] is True
    assert res["ambient_max"] == F(-1)
    w2 = [(0, 1, 0, 0)] * 4
    res2 = core.certificate_blind_weight(table, 4, w2, ach)
    assert res2["certified_blind"] is True
    assert res2["ambient_max"] == F(2)


def test_results_structure_and_no_omega_claim():
    res = load_results()
    assert len(res["primary_sources"]["sources"]) >= 6
    assert len(res["open_ledger"]) >= 6
    assert len(res["residual_risks"]) >= 5
    assert len(res["novelty_verdicts"]) >= 4
    assert res["exact_results"]["stab_dim_T_trivial_T_pauli"] == {
        "T_trivial": 8, "T_pauli": 11
    }
    assert res["exact_results"]["support_functional_separator"] == {
        "ghz_class": "-3/2", "w_class": "-2"
    }
    # no omega claim is made
    text = json.dumps(res).lower()
    assert "omega>2" in text or "omega > 2" in text
    assert res["diagonal_blindness"]["F2_2"]["all_identical"] is True
    assert res["diagonal_blindness"]["F2_3"]["all_identical"] is True
