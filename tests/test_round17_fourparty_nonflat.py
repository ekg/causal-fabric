"""Round-17 Wave-4 lane `round17_fourparty_nonflat` tests.

All evidence is exact int/Fraction/Gaussian-rational arithmetic; no floating
point, no randomness, no wall clock, no sibling-lane imports.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

import pytest

from experiments.round17_fourparty_nonflat import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_fourparty_nonflat"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round17_fourparty_nonflat.py"

ALLOWED_STATUS = {
    "proved", "independently reproduced", "numerically supported",
    "conjectural", "refuted",
}
CLAIM_COLUMNS = [
    "id", "claim", "status", "evidence", "source", "assumptions",
    "strongest_objection", "owner", "round",
]
OWNED = [
    "experiments/round17_fourparty_nonflat/__init__.py",
    "experiments/round17_fourparty_nonflat/core.py",
    "experiments/round17_fourparty_nonflat/run_all.py",
    "experiments/round17_fourparty_nonflat/notes.md",
    "experiments/round17_fourparty_nonflat/claims.tsv",
    "tests/test_round17_fourparty_nonflat.py",
]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def _assert_no_floats(obj, path="root"):
    if isinstance(obj, float):
        raise AssertionError(f"float at {path}")
    if isinstance(obj, dict):
        for k, v in obj.items():
            _assert_no_floats(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _assert_no_floats(v, f"{path}[{i}]")


# ---------------------------------------------------------------------------
# Structural / provenance / schema
# ---------------------------------------------------------------------------


def test_ast_imports_only_stdlib_and_lane():
    allowed = "experiments.round17_fourparty_nonflat"
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.") or alias.name.startswith(allowed)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if node.level and node.level >= 1:
                    continue
                assert not mod.startswith("experiments.") or mod.startswith(allowed)


def test_exact_code_contains_no_float_literals():
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), (
                    f"float/complex literal {node.value!r} in {path.name}"
                )


def test_manifest_hashes_match_committed_files(results):
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round17_fourparty_nonflat"
    assert manifest["owner"] == "round17-fourparty-nonflat"
    assert manifest["round"] == 17
    assert manifest["prefix"] == "R17FOUR2-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round17_fourparty_nonflat.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_fourparty_nonflat.py"
    assert manifest["check_count"] == results["check_count"]
    assert manifest["check_failures"] == 0
    assert set(OWNED) <= set(manifest["source_sha256"])
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert want, rel
        assert _sha256(p) == want, rel


def test_claims_schema_and_bounds():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert 15 <= len(rows) <= 22
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        assert r["id"].startswith("R17FOUR2-"), r["id"]
        assert r["status"] in ALLOWED_STATUS, r
        assert r["owner"] == "round17-fourparty-nonflat", r
        assert r["round"] == "17", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)
    statuses = {r["status"] for r in rows}
    assert "proved" in statuses and "refuted" in statuses
    assert "conjectural" in statuses and "independently reproduced" in statuses
    joined = " ".join(r["claim"] for r in rows).lower()
    assert "coboundary" in joined and "non-flat" in joined and "open" in joined


def test_results_schema_and_exact_labels(results):
    for key in (
        "lane", "owner", "round", "prefix", "definitions", "twisted_order4",
        "class_k", "nonflat_qubit_pair", "rectangle_family_scan",
        "symmetric_family_scan", "cited_families", "citations", "parameters",
        "checks", "check_count", "check_failures", "evidence_conventions",
        "web_search_verification",
    ):
        assert key in results
    assert results["check_failures"] == 0
    assert results["check_count"] == len(results["checks"]) >= 30
    _assert_no_floats(results)
    conv = results["evidence_conventions"]
    assert conv["exact_arithmetic"].startswith("integers")
    assert "no floating point" in conv["exact_arithmetic"]
    assert "conditional" in conv["source_conditionality"].lower()
    caps = results["parameters"]["caps"]
    assert caps["twisted_group_order"] == 4
    assert caps["normalised_pm1_cocycles"] == 16
    assert caps["rectangle_combinations_scanned"] == 4096
    assert caps["symmetric_combinations_scanned"] == 242
    assert results["web_search_verification"]["response_id"] == "my0c5v2qlrmkhm"


def test_run_all_is_deterministic_and_matches_committed_json():
    committed = RESULTS_PATH.read_text(encoding="utf-8")
    r1 = run_all.serialize_results(run_all.build_results())
    assert r1 == committed
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round17_fourparty_nonflat.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert "results_sha256" in proc.stdout
    assert RESULTS_PATH.read_text(encoding="utf-8") == committed


# ---------------------------------------------------------------------------
# Independent exact re-checks: twisted order-4 pair
# ---------------------------------------------------------------------------


def test_twisted_pair_resolution(results):
    dims = [4, 4, 4, 4]
    T0 = core.twisted_tensor(core.cocycle_trivial)
    Ta = core.twisted_tensor(core.cocycle_alternating)
    assert len(T0) == len(Ta) == 16
    # diagonal unitary f(a)=(-1)^(a1 a2)
    fdiag = [(core.alternating_diagonal_phase(a), F(0)) for a in range(4)]
    assert fdiag == [(F(1), F(0)), (F(1), F(0)), (F(1), F(0)), (F(-1), F(0))]
    assert core.diagonal_is_unitary(fdiag) is True
    mapped = core.apply_local_diagonal(T0, [fdiag, fdiag, fdiag, [(F(1), F(0))] * 4])
    assert mapped == Ta
    # coboundary identity
    for a in range(4):
        for b in range(4):
            alpha = -1 if core.cocycle_alternating(a, b) else 1
            fa = core.alternating_diagonal_phase(a)
            fb = core.alternating_diagonal_phase(b)
            fab = core.alternating_diagonal_phase(a ^ b)
            assert F(alpha) == fa * fb * fab
    prof0 = core.labelled_profile(T0, dims)
    profa = core.labelled_profile(Ta, dims)
    assert len(prof0) == 14
    assert core.profile_signature(prof0) == core.profile_signature(profa)
    for label in prof0:
        assert prof0[label]["charpoly"] == profa[label]["charpoly"]
    tw = results["twisted_order4"]
    assert tw["prior_lane_pair_resolution"]["explicit_local_diagonal_unitary"]["unitary_map_equals_T_alternating"] is True
    assert tw["prior_lane_pair_resolution"]["coboundary_verified"] is True


def test_twisted_algebra_certificates(results):
    alt = core.twisted_algebra_certificate(core.cocycle_alternating)
    triv = core.twisted_algebra_certificate(core.cocycle_trivial)
    pauli = core.twisted_algebra_certificate(core.cocycle_pauli)
    assert alt["commutative_structure_constants"] is True
    assert alt["centre_dimension"] == 4
    assert alt["character_table_verified"] is True
    assert alt["algebra_type"] == "C^4 (split commutative)"
    assert triv["commutative_structure_constants"] is True
    assert pauli["commutative_structure_constants"] is False
    assert pauli["centre_dimension"] == 1
    assert pauli["explicit_M2_matrix_representation_verified"] is True
    assert pauli["matrix_basis_rank"] == 4
    assert pauli["algebra_type"] == "M_2(C)"
    # the committed results say the same
    pl = results["twisted_order4"]["prior_lane_pair_resolution"]
    assert pl["algebra_alternating"]["algebra_type"] == "C^4 (split commutative)"
    assert results["twisted_order4"]["true_pauli_cocycle_pair"]["algebra_pauli"]["algebra_type"] == "M_2(C)"


def test_twisted_matched_profiles(results):
    dims = [4, 4, 4, 4]
    T0 = core.twisted_tensor(core.cocycle_trivial)
    Tp = core.twisted_tensor(core.cocycle_pauli)
    p0 = core.labelled_profile(T0, dims)
    pp = core.labelled_profile(Tp, dims)
    assert core.profile_signature(p0) == core.profile_signature(pp)
    for label in p0:
        assert p0[label]["charpoly"] == pp[label]["charpoly"]
    # cut ranks and flatness
    assert p0["0"]["rank"] == 4 and p0["0"]["flat"] is True
    assert p0["0"]["nonzero_eigenvalue"] == "1/4"
    assert p0["0,1"]["rank"] == 4 and p0["0,1"]["flat"] is True
    assert p0["0,1"]["nonzero_eigenvalue"] == "1/4"
    assert p0["0,1"]["charpoly_degree"] == 16
    for label in ("0,2", "0,3"):
        assert p0[label]["rank"] == 16 and p0[label]["flat"] is True
        assert p0[label]["nonzero_eigenvalue"] == "1/16"
    # exact rank 16: support 16 and max flattening rank 16
    assert max(d["rank"] for d in p0.values()) == 16
    tw = results["twisted_order4"]
    assert tw["exact_tensor_rank"] == 16 and tw["border_rank"] == 16
    assert tw["balanced"] is True and tw["concise"] is True and tw["connected"] is True
    assert tw["maximal_rank_flat_all_cuts"] is False


def test_twisted_pt_invariant(results):
    dims = [4, 4, 4, 4]
    T0 = core.twisted_tensor(core.cocycle_trivial)
    Ta = core.twisted_tensor(core.cocycle_alternating)
    Tp = core.twisted_tensor(core.cocycle_pauli)
    v0 = core.pt_invariant_01(T0, dims, want_charpoly=True)
    va = core.pt_invariant_01(Ta, dims, want_charpoly=False)
    vp = core.pt_invariant_01(Tp, dims, want_charpoly=True)
    assert v0["rank"] == 4 and va["rank"] == 4 and vp["rank"] == 16
    assert v0["charpoly"] != vp["charpoly"]
    pt = results["twisted_order4"]["true_pauli_cocycle_pair"]["partial_transpose_invariant"]
    assert pt["trivial_rank"] == 4 and pt["alternating_rank"] == 4 and pt["pauli_rank"] == 16
    assert pt["separates_trivial_from_pauli"] is True


def test_cocycle_enumeration(results):
    ce = core.cocycle_enumeration()
    assert ce["normalised_pm1_cocycle_count"] == 16
    assert ce["f2_gauge_rank_on_16_pairs"] == 8
    assert ce["diagonal_pm1_gauge_class_count"] == 8
    assert ce["class_sizes"] == [2] * 8
    assert ce["pt01_rank_cocycle_counts"] == {"4": 8, "16": 8}
    assert ce["f2_coboundary_count"] == 2
    assert ce["alternating_is_nonzero_f2_coboundary"] is True
    assert ce["trivial_and_alternating_same_class"] is True
    assert ce["trivial_and_pauli_same_class"] is False
    assert results["twisted_order4"]["cocycle_enumeration"]["diagonal_pm1_gauge_class_count"] == 8


# ---------------------------------------------------------------------------
# Independent exact re-checks: class K and non-flat rectangle pair
# ---------------------------------------------------------------------------


def test_class_k_statements(results):
    ck = results["class_k"]
    assert "E_theta(T)=E_theta(S)" in ck["flat_matched_pair_theorem"]
    assert "E^theta(T)=E^theta(S)" in ck["flat_matched_pair_theorem"]
    st = ck["complex_conjugation_invariance"]["statement"]
    assert "E_theta(C(T))=E_theta(T)" in st
    assert "E^theta(C(T))=E^theta(T)" in st
    assert "blind on a complex-conjugate pair" in st
    assert "does not assert invariance" in ck["complex_conjugation_invariance"]["scope_warning"]
    rs = ck["rank_sum_samples_twisted_pair"]["cut_ranks"]
    assert rs["singleton_ranks"] == [4, 4, 4, 4]
    assert rs["two_two_ranks"] == [4, 16, 16]
    assert rs["uniform_over_7_bipartitions_exponent"] == "18/7"
    assert rs["uniform_over_3_two_two_cuts_exponent"] == "10/3"
    assert rs["singleton_uniform_exponent"] == "2"
    # open targets preserved
    joined = " ".join(ck["open_targets"]).lower()
    assert "omega > 2" in joined and "exotic" in joined
    assert any("geometric" in x.lower() for x in ck["open_targets"])


def test_rectangle_balance_and_pair(results):
    cert = core.rect_balance_lemma_certificate()
    assert all(cert["off_diagonal_coherence_zero_by_disjoint_other_supports"].values())
    cT = [core.cf(1, 1), core.cf(1, 0), core.cf(1, 0), core.cf(1, 1)]
    cTb = [core.gconj(x) for x in cT]
    assert core.rectangle_balanced(cT) is True
    assert core.rectangle_balanced(cTb) is True
    T = core.rectangle_tensor(cT)
    Tb = core.rectangle_tensor(cTb)
    dims = [2, 2, 2, 2]
    pT = core.labelled_profile(T, dims)
    pTb = core.labelled_profile(Tb, dims)
    assert core.profile_signature(pT) == core.profile_signature(pTb)
    for label in pT:
        assert pT[label]["charpoly"] == pTb[label]["charpoly"]
    # balanced, concise, connected
    for p in range(4):
        assert pT[str(p)]["rank"] == 2 and pT[str(p)]["flat"] is True
        assert pT[str(p)]["nonzero_eigenvalue"] == "1/2"
    assert all(d["rank"] > 1 for d in pT.values())
    # non-flat 2|2 cuts with exact charpolys
    assert pT["0,1"]["rank"] == 2 and pT["0,1"]["flat"] is False
    assert pT["0,1"]["charpoly"] == ["1", "-1", "5/36", "0", "0"]
    assert pT["0,2"]["rank"] == 4 and pT["0,2"]["flat"] is False
    assert pT["0,2"]["charpoly"] == ["1", "-1", "13/36", "-1/18", "1/324"]
    assert pT["0,3"]["rank"] == 4 and pT["0,3"]["flat"] is False
    assert pT["0,3"]["charpoly"] == ["1", "-1", "13/36", "-1/18", "1/324"]
    nf = results["nonflat_qubit_pair"]["pair"]
    assert nf["matched_complete_labelled_profile"] is True
    assert nf["balanced"] is True and nf["concise"] is True and nf["connected"] is True
    assert nf["all_cuts_flat"] is False


def test_nonflat_pair_rank(results):
    dims = [2, 2, 2, 2]
    T = core.rectangle_tensor([core.cf(1, 1), core.cf(1, 0), core.cf(1, 0), core.cf(1, 1)])
    assert len(T) == 4
    cs = core.cut_spectrum(T, dims, (0, 2))
    assert cs["rank"] == 4
    # support 4 >= rank >= flattening rank 4
    p = results["nonflat_qubit_pair"]["pair"]
    assert p["exact_tensor_rank"] == 4 and p["border_rank"] == 4


def test_nonflat_pair_invariant(results):
    cT = [core.cf(1, 1), core.cf(1, 0), core.cf(1, 0), core.cf(1, 1)]
    T = core.rectangle_tensor(cT)
    Tb = core.rectangle_tensor([core.gconj(x) for x in cT])
    vT = core.invariant_33_contraction(T, core.INV33_PI)
    vTb = core.invariant_33_contraction(Tb, core.INV33_PI)
    assert vT == (F(42), F(4))
    assert vTb == (F(42), F(-4))
    assert vTb == core.gconj(vT)
    assert vT[1] != 0
    # scaling by lambda = 1+i multiplies by |lambda|^6 = 8
    lam = core.cf(1, 1)
    scaled = {k: core.gm(v, lam) for k, v in T.items()}
    assert core.invariant_33_contraction(scaled, core.INV33_PI) == (F(8) * vT[0], F(8) * vT[1])
    # rational orthogonal covariance
    Q = [[F(3, 5), F(-4, 5)], [F(4, 5), F(3, 5)]]
    TQ = core.apply_local_matrix_qubit(T, Q)
    assert core.invariant_33_contraction(TQ, core.INV33_PI) == vT
    inv = results["nonflat_qubit_pair"]["pair"]["invariant_33"]
    assert inv["T_value"] == ["42", "4"]
    assert inv["Tbar_value"] == ["42", "-4"]
    assert inv["nonzero_imaginary_part"] is True
    assert inv["scaling_by_1_plus_i_check"] is True
    assert inv["rational_orthogonal_covariance_check"] is True


# ---------------------------------------------------------------------------
# Bounded scans and provenance
# ---------------------------------------------------------------------------


def test_rectangle_scan_counts(results):
    rs = core.rectangle_family_scan()
    assert rs["combinations_scanned"] == 4096
    assert rs["balanced_states"] == 1024
    assert rs["matched_B_classes"] == 6
    assert rs["classes_with_nonflat_two_two_cuts"] == 4
    assert rs["classes_separated_by_tested_invariants"] == 4
    assert rs["separated_nonflat_classes"] == 2
    committed = results["rectangle_family_scan"]
    for key in (
        "combinations_scanned", "balanced_states", "matched_B_classes",
        "classes_with_nonflat_two_two_cuts", "classes_separated_by_tested_invariants",
        "separated_nonflat_classes", "separated_allflat_classes",
    ):
        assert rs[key] == committed[key], key


def test_symmetric_scan_counts(results):
    ss = core.symmetric_family_scan()
    assert ss["combinations_scanned"] == 242
    assert ss["balanced_states"] == 38
    assert ss["matched_B_classes"] == 6
    assert ss["classes_with_nonflat_two_two_cuts"] == 5
    assert ss["separated_nonflat_classes"] == 0
    assert ss["separated_allflat_classes"] == 1
    committed = results["symmetric_family_scan"]
    for key in (
        "combinations_scanned", "balanced_states", "matched_B_classes",
        "classes_with_nonflat_two_two_cuts", "classes_separated_by_tested_invariants",
        "separated_nonflat_classes", "separated_allflat_classes",
    ):
        assert ss[key] == committed[key], key


def test_cited_families_no_go_and_citations(results):
    cf = results["cited_families"]
    assert "D4_Q8" in cf["order8_group_tensors"]["facts"]
    assert "no matched-B pair with non-flat 2|2 cuts and distinct GL orbits" in \
        cf["order8_group_tensors"]["scoped_conclusion"]
    assert "all 14 labelled cuts maximally-rank flat" in cf["oa_ame_d4"]["facts"]["profiles"]
    assert "all cuts flat" in cf["bell_lift_T1_T2"]["facts"]["profiles"]
    cit = results["citations"]
    assert len(cit) >= 7
    for entry in cit:
        assert entry["url"].startswith("https://")
        assert entry["version"] and entry["theorem"]
    urls = " ".join(e["url"] for e in cit)
    assert "quant-ph/0109033" in urls
    assert "2212.06737" in urls
    assert "1404.3586" in urls
    assert "1709.07851" in urls
    assert "2604.18283" in urls
    assert "2604.01386" in urls
    assert "2601.21553" in urls
    assert "10.5281/zenodo.25205987" in urls
    ws = results["web_search_verification"]
    assert ws["performed"] == "yes" and ws["response_id"] == "my0c5v2qlrmkhm"
    assert len(ws["queries"]) >= 3
