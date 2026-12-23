"""Round-17 lane `isospectral` tests: exact certificates and schema.

All evidence is exact int/Fraction/cyclotomic arithmetic; no floating point.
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

from experiments.round17_isospectral import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_isospectral"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round17_isospectral.py"

ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported",
                  "conjectural", "refuted"}
CLAIM_COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]
OWNED = [
    "experiments/round17_isospectral/__init__.py",
    "experiments/round17_isospectral/core.py",
    "experiments/round17_isospectral/run_all.py",
    "experiments/round17_isospectral/notes.md",
    "experiments/round17_isospectral/claims.tsv",
    "tests/test_round17_isospectral.py",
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
    allowed = "experiments.round17_isospectral"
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
                    f"float/complex literal {node.value!r} in {path.name}")


def test_manifest_hashes_match_committed_files(results):
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round17_isospectral"
    assert manifest["owner"] == "round17-isospectral"
    assert manifest["round"] == 17
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(RESULTS_PATH)
    assert manifest["results_bytes"] == RESULTS_PATH.stat().st_size
    assert manifest["command"] == "python3 -m experiments.round17_isospectral.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_isospectral.py"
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
    assert 14 <= len(rows) <= 20
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        assert r["id"] and not r["id"].startswith("R17"), r
        assert r["status"] in ALLOWED_STATUS, r
        assert r["owner"] == "round17-isospectral", r
        assert r["round"] == "17", r
        for col in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
            assert r[col].strip(), (r["id"], col)
    assert any(r["status"] == "conjectural" for r in rows)
    assert any("obstruction" in r["claim"].lower() for r in rows)


def test_results_schema_and_exact_labels(results):
    for key in ("definitions", "group_tensors", "oa_ame", "twisted_family",
                "three_to_four_obstruction", "ranks", "restriction",
                "obstructions", "citations", "parameters", "checks",
                "check_count", "check_failures", "evidence_conventions"):
        assert key in results
    assert results["check_failures"] == 0
    assert results["check_count"] == len(results["checks"]) >= 25
    _assert_no_floats(results)
    conv = results["evidence_conventions"]
    assert conv["exact_arithmetic"].startswith("integers")
    assert "no floating point" in conv["exact_arithmetic"]
    assert "conditional" in conv["source_conditionality"].lower()
    caps = results["parameters"]["caps"]
    assert caps["group_orders"] == [8]
    assert caps["oa_orders"] == [3, 4]
    assert caps["lu_invariant_degree"] == 4


def test_run_all_is_deterministic_and_matches_committed_json():
    committed = RESULTS_PATH.read_text(encoding="utf-8")
    r1 = run_all.serialize_results(run_all.build_results())
    assert r1 == committed
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round17_isospectral.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    assert "results_sha256" in proc.stdout
    assert RESULTS_PATH.read_text(encoding="utf-8") == committed


# ---------------------------------------------------------------------------
# Independent exact re-checks
# ---------------------------------------------------------------------------

def test_group_tensors_and_indecomposability(results):
    d8, m8, i8 = core.group_z8()
    dd, md, id4 = core.group_d4()
    dq, mq, iq = core.group_q8()
    for d, m, inv in ((d8, m8, i8), (dd, md, id4), (dq, mq, iq)):
        assert core._group_axioms(m, inv, d) is True
        cert = core.direct_indecomposable_certificate(m, inv, d)
        assert cert["directly_indecomposable"] is True
    T8 = core.group_tensor_4(m8, i8, 8)
    Td = core.group_tensor_4(md, id4, 8)
    Tq = core.group_tensor_4(mq, iq, 8)
    assert len(T8) == len(Td) == len(Tq) == 512
    p8 = core.labelled_profile(T8, [8] * 4)
    pd = core.labelled_profile(Td, [8] * 4)
    pq = core.labelled_profile(Tq, [8] * 4)
    assert core.labelled_signature(pd) == core.labelled_signature(pq)
    assert core.labelled_signature(p8) != core.labelled_signature(pd)
    assert pd["0,2"]["rank"] == 20 and pd["0,2"]["flat"] is False
    assert p8["0,2"]["rank"] == 8 and p8["0,2"]["flat"] is True
    gt = results["group_tensors"]
    assert gt["D4_vs_Q8_labelled_equal"] is True
    assert gt["abelian_vs_nonabelian_labelled_equal"] == {"D4": False, "Q8": False}


def test_d4_q8_full_characteristic_polynomials(results):
    groups = results["group_tensors"]["groups"]
    pd = groups["D4"]["labelled_profile"]
    pq = groups["Q8"]["labelled_profile"]
    assert len(pd) == len(pq) == 14
    for label in pd:
        cd, cq = pd[label]["charpoly"], pq[label]["charpoly"]
        assert cd == cq, label
        assert len(cd) == pd[label]["charpoly_degree"] + 1
        assert len(cd) == pd[label]["dim_A"] + 1
        assert cd[0] == "1"
        assert int(pd[label]["charpoly_zero_multiplicity"]) == pd[label]["zeros"]
        assert cd[-pd[label]["zeros"]:] == ["0"] * pd[label]["zeros"] if pd[label]["zeros"] else True
    cross = pd["0,2"]
    assert cross["rank"] == 20 and cross["flat"] is False
    assert cross["charpoly_degree"] == 64
    assert cross["charpoly_zero_multiplicity"] == 44
    assert cross["charpoly"][-44:] == ["0"] * 44
    # trace coefficient: -sum eigenvalues = -1
    assert cross["charpoly"][1] == "-1"


def test_abelian_group_tensor_all_cuts_flat_rank8():
    d, m, inv = core.group_z8()
    T = core.group_tensor_4(m, inv, d)
    prof = core.labelled_profile(T, [8] * 4)
    assert len(prof) == 14
    for label, data in prof.items():
        assert data["rank"] == 8 and data["flat"] is True
        assert data["nonzero_eigenvalue"] == "1/8"
        assert data["zeros"] == data["dim_A"] - 8


def test_z8_fourier_and_alder_strassen_numbers(results):
    cert = core.z8_fourier_certificate()
    assert cert["mismatches"] == 0 and cert["tuples_checked"] == 4096
    rk = results["ranks"]
    assert rk["abelian_group_tensor_rank"]["T_Z8_rank"] == 8
    assert rk["alder_strassen_applicability"]["alder_strassen_lower_bound"] == 2 * 8 - 5 == 11
    assert rk["alder_strassen_applicability"]["upper_bound_via_rank(M_2)=7"] == 4 * 1 + 7 == 11
    assert rk["group_tensor_rank_bounds"]["R_T_D4_lower"] == 11
    assert rk["group_tensor_rank_bounds"]["R_T_Q8_lower"] == 11
    for name in ("Z8", "D4", "Q8"):
        lemma = results["group_tensors"]["groups"][name]["rank_lower_bound_lemma"]
        assert lemma["fibre_counts_constant_d"] is True
        assert lemma["identity_mismatches"] == 0
    assert results["group_tensors"]["groups"]["D4"]["commutator_conjugacy"]["irrep_degrees"] == [1, 1, 1, 1, 2]
    assert results["group_tensors"]["groups"]["Q8"]["commutator_conjugacy"]["conjugacy_class_count"] == 5


def test_oa_d4_isospectral_and_flat(results):
    rows = core.ols_za_zb(4, None)
    cert = core.oa_certificate(rows, 4)
    assert cert["is_IrOA_d2_4_d_2"] is True
    Tp = core.oa_state(rows, 4, {})
    Tf = core.oa_state(rows, 4, {(0, 0): -1})
    pp = core.labelled_profile(Tp, [4] * 4)
    pf = core.labelled_profile(Tf, [4] * 4)
    assert core.labelled_signature(pp) == core.labelled_signature(pf)
    for label, data in pp.items():
        A = tuple(int(x) for x in label.split(","))
        if len(A) == 1 or len(A) == 3:
            assert data["rank"] == 4 and data["flat"] is True
            assert data["nonzero_eigenvalue"] == "1/4"
        else:
            assert data["rank"] == 16 and data["flat"] is True
            assert data["nonzero_eigenvalue"] == "1/16"
            assert data["zeros"] == 0
    assert results["oa_ame"]["d4"]["exact_tensor_rank"] == 16
    assert results["oa_ame"]["d4"]["border_rank"] == 16


def test_lu_invariant_and_polynomial(results):
    rows = core.ols_za_zb(4, None)
    v_plus = core.lu_invariant_eq21_value(rows, 4, 1, (0, 0))
    v_flip = core.lu_invariant_eq21_value(rows, 4, -1, (0, 0))
    assert (v_plus, v_flip) == (256, 208)
    assert F(v_plus, 4 ** 8) == F(1, 256)
    assert F(v_flip, 4 ** 8) == F(13, 4096)
    d4 = results["oa_ame"]["d4"]
    assert d4["lu_invariant_difference_unit_scale"] == 48
    assert d4["lu_invariant_difference_normalized"] == "3/4096"
    poly = d4["lu_invariant_eq21_polynomial_unit_scale"]["polynomial"]
    assert poly == {"0,0": 183, "0,1": 12, "1,0": 12, "1,1": 48, "4,4": 1}
    # evaluate polynomial at alpha=1 and alpha=-1 (conj = same for +-1)
    def ev(alpha):
        total = 0
        for key, coeff in poly.items():
            p, q = (int(x) for x in key.split(","))
            total += coeff * (alpha ** p) * (alpha ** q)
        return total
    assert ev(1) == 256 and ev(-1) == 208
    # on |alpha|=1: 183 + 48 + 1 + 12(alpha + conj alpha) = 232 + 12(...)
    assert poly["0,0"] + poly["1,1"] + poly["4,4"] == 232
    assert poly["1,0"] == poly["0,1"] == 12
    assert d4["main_effect_gauge"]["main_effect_rank"] == 13
    assert d4["single_row_flip_in_gauge"] is False
    assert results["oa_ame"]["d3"]["main_effect_gauge"]["main_effect_rank"] == 9


def test_twisted_family_and_three_to_four():
    tw = core.twisted_family_analysis()
    assert tw["complete_labelled_profiles_equal"] is True
    assert tw["trivial_max_cut_rank"] == 16 == tw["cocycle_max_cut_rank"] == tw["exact_tensor_rank"]
    assert tw["eq21_separates"] is False
    tf = core.three_to_four_obstruction()
    assert tf["three_party_pair"]["complete_B_equal"] is True
    assert tf["three_party_pair"]["exact_ranks"] == {"C4": 4, "M2": 7}
    assert tf["split_party3_extension"]["isospectral"] is False
    assert tf["split_party3_extension"]["cut_0_2_rank_C4"] == 4
    assert tf["split_party3_extension"]["cut_0_2_rank_M2"] == 2
    assert tf["split_party3_extension"]["cut_0_3_rank_M2"] == 8
    assert tf["duplicate_output_extension"]["isospectral"] is False
    assert tf["duplicate_output_extension"]["cut_0_2_rank_C4"] == 16
    assert tf["duplicate_output_extension"]["cut_0_2_rank_M2"] == 8


def test_negative_findings_and_citations(results):
    obs = results["obstructions"]
    assert len(obs["negative_findings"]) >= 9
    joined = " ".join(obs["negative_findings"]).lower()
    assert "refuted" in joined
    assert "geometric price" in joined
    assert "open" in joined
    lit = results["citations"]["literature"]
    assert len(lit) >= 5
    for entry in lit:
        assert entry["url"].startswith("https://")
        assert entry["theorem"]
        assert entry["version"]
    urls = " ".join(e["url"] for e in lit)
    assert "1404.3586" in urls and "2212.06737" in urls and "0304-3975" in urls
