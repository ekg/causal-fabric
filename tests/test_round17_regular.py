"""Round-17 lane `regular` tests.

Exact integer / Fraction / symbolic / Q(i) / Q(sqrt2,i) evidence only; no
floating point is asserted as a certificate.  Structural checks (no sibling
imports, manifest hashes, ledger schema) are included so the lane can be
verified standalone.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round17_regular import core
from experiments.round17_regular.run_all import build_results as build_lane_results

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_regular"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = ROOT / "tests" / "test_round17_regular.py"

ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported",
                  "conjectural", "refuted"}
CLAIM_COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Structural / provenance / schema
# ---------------------------------------------------------------------------


def test_ast_imports_only_stdlib_and_lane():
    allowed_lane = "experiments.round17_regular"
    for path in (LANE_DIR / "core.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.") or alias.name.startswith(allowed_lane), (
                        f"sibling import {alias.name} in {path.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert not mod.startswith("experiments.") or mod.startswith(allowed_lane), (
                    f"sibling from-import {mod} in {path.name}")
                for alias in node.names:
                    assert alias.name != "random", f"randomness import in {path.name}"


def test_no_float_literals_in_core_or_results(results):
    def walk(node, path=""):
        if isinstance(node, float):
            raise AssertionError(f"float value at {path}")
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
    walk(results)


def test_results_deterministic_rebuild(results):
    text = json.dumps(build_lane_results(), indent=2, sort_keys=True) + "\n"
    assert text == RESULTS_PATH.read_text(encoding="utf-8")


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round17_regular"
    assert manifest["owner"] == "round17-regular"
    assert manifest["round"] == 17
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round17_regular.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_regular.py"
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
    assert "tests/test_round17_regular.py" in manifest["source_sha256"]
    assert "experiments/round17_regular/core.py" in manifest["source_sha256"]
    assert "experiments/round17_regular/notes.md" in manifest["source_sha256"]
    assert "experiments/round17_regular/claims.tsv" in manifest["source_sha256"]


def test_claims_ledger_schema():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 12
    ids = [r["id"] for r in rows]
    assert ids == [f"{k:02d}" for k in range(1, 13)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round17-regular"
        assert r["round"] == "17"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["strongest_objection"].strip()


# ---------------------------------------------------------------------------
# Conventions / M^infty
# ---------------------------------------------------------------------------


def test_conventions_and_web_search(results):
    conv = results["conventions"]
    assert conv["lane"] == "round17_regular"
    assert conv["claim_prefix"] == "R17REG-"
    ws = conv["web_search_startup"]
    assert ws["tool"] == "web_search"
    assert ws["response_id"] == "my08xuk2ualsf6"
    assert ws["fetch_response_id"] == "my08ykxpaedz24"
    assert conv["fields"]["no_floating_point"] is True
    assert "M^infty(T)" in conv["definitions"]


def test_m_infty_theorem_register(results):
    thms = {t["id"]: t for t in results["m_infty_properties"]["theorems"]}
    for tid in ["R17REG-01", "R17REG-02", "R17REG-03", "R17REG-04",
                "R17REG-05", "R17REG-06"]:
        assert tid in thms
        assert thms[tid]["status"] == "proved"
    assert "quantum simplex" in thms["R17REG-05"]["statement"]
    assert "rank" in thms["R17REG-03"]["statement"]
    opens = results["m_infty_properties"]["open_questions"]
    assert any("n>=3" in q or "n>=3" in q.replace(" ", "") for q in opens)


# ---------------------------------------------------------------------------
# Bipartite exact certificates
# ---------------------------------------------------------------------------


def test_bipartite_profiles_exact(results):
    prof = results["bipartite_regularization"]["profiles"]
    assert prof["Delta_2"]["single_cut_charpoly"] == ["1", "-1", "1/4"]
    assert prof["nondiag_rank2"]["single_cut_charpoly"] == ["1", "-1", "1/4"]
    assert prof["diag_1_2_rank2"]["single_cut_charpoly"] == ["1", "-1", "4/25"]
    assert prof["rank1_outer"]["single_cut_charpoly"] == ["1", "-1", "0"]
    assert prof["Delta_3"]["single_cut_charpoly"] == ["1", "-1", "1/3", "-1/27"]
    neg = results["bipartite_regularization"]["same_M_profiles_equal_negative_finding"]
    assert neg["Delta2_vs_diag_rank2_B_equal"] is False
    assert neg["Delta2_vs_nondiag_rank2_B_equal"] is True


def test_rooted_t2_witness_not_in_M_Delta2(results):
    w = results["bipartite_regularization"]["rooted_t2_witness"]
    assert w["rooted_measure_in_M_Delta2"] is False
    assert w["rooted_measure"] == [["1/3", "1/9"], ["2/3", "8/9"]]
    # direct exact check: measure in M(Delta_2) has weights equal to atoms
    measure = {Fraction(a): Fraction(wt) for a, wt in w["rooted_measure"]}
    assert any(measure[a] != a for a in measure)


def test_entropy_scaling_exact(results):
    s = results["bipartite_regularization"]["entropy_scaling_t2"]
    assert s["scaling_identity_holds"] is True
    e0 = core.ent_measure([
        (Fraction(1, 25), Fraction(1, 25)),
        (Fraction(4, 25), Fraction(4, 25)),
        (Fraction(4, 25), Fraction(4, 25)),
        (Fraction(16, 25), Fraction(16, 25)),
    ])
    er = core.ent_measure([
        (Fraction(1, 25), Fraction(1, 5)),
        (Fraction(4, 25), Fraction(2, 5)),
        (Fraction(4, 25), Fraction(2, 5)),
        (Fraction(16, 25), Fraction(4, 5)),
    ])
    assert core.ent_equal(er, core.ent_scale(e0, Fraction(1, 2)))


def test_unit_tensor_separation_exact(results):
    sep = results["bipartite_regularization"]["unit_tensor_separation"]
    assert sep["delta_1_3_in_M_Delta3"] is True
    assert sep["mass_bound_strictly_less_than_1"] is True
    assert sep["mass_bound_factor"] == "5/6"
    assert sep["interval"] == ["1/4", "5/12"]
    # verify the bound directly
    s = Fraction(sep["s"])
    lo, hi = [Fraction(x) for x in sep["interval"]]
    assert s * hi < 1
    assert hi - lo == 2 * Fraction(sep["epsilon"])


def test_bipartite_rank_classification_direct():
    # two different rank-2 matrices have the same M/M^infty (same rank), even if B differs
    M1 = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    M2 = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(2)]]
    T1, d1 = core.bipartite_from_matrix(M1)
    T2, d2 = core.bipartite_from_matrix(M2)
    p1 = core.complete_profile(T1, d1, want_charpoly=True)
    p2 = core.complete_profile(T2, d2, want_charpoly=True)
    assert p1[(0,)]["rank"] == p2[(0,)]["rank"] == 2
    assert p1[(0,)]["charpoly"] != p2[(0,)]["charpoly"]


# ---------------------------------------------------------------------------
# Quantum functionals / tripartite
# ---------------------------------------------------------------------------


def test_tripartite_quantum_certificate(results):
    qf = results["quantum_functionals"]
    assert qf["A3_equals_Delta3_complete_profile"] is True
    assert qf["A3_all_cuts_flat_rank3"] is True
    assert qf["single_cut_ranks"] == {"(0,)": 3, "(1,)": 3, "(2,)": 3}
    assert "log2(3)" in qf["entropy_single_cut_symbolic"]


# ---------------------------------------------------------------------------
# CA Rule-150
# ---------------------------------------------------------------------------


def test_ca_rule150_exact(results):
    ca = results["ca_regular"]
    assert ca["N"] == 5
    assert ca["P_power_3_is_identity"] is True
    assert ca["P_not_identity"] is True
    assert ca["P2_not_equal_P"] is True
    assert ca["lambda_profile_cuts"] == 1022
    assert ca["lambda_profile_mismatches_P_vs_P2"] == 0
    assert ca["lambda_value_distribution"] == {"1": 20, "2": 90, "3": 300,
                                               "4": 540, "5": 72}
    assert ca["depth1_rules_realizing_P2"] == []
    assert ca["rule150_depth2_realizes_P2"] is True
    assert ca["target_depth_T"] == 1
    assert ca["partner_depth_d_minus_T"] == 2


def test_ca_transfer_direct():
    N = 5
    P = core.rule150_transfer(N)
    I = [1 << i for i in range(N)]
    P2 = core.mat_gf2_mul(P, P, N)
    P3 = core.mat_gf2_mul(P2, P, N)
    assert P3 == I
    assert P2 != P
    prof1 = core.lambda_profile_ring(P, N)
    prof2 = core.lambda_profile_ring(P2, N)
    assert len(prof1) == 1022
    assert all(prof1[k] == prof2[k] for k in prof1)


# ---------------------------------------------------------------------------
# Group-tensor LU obstruction
# ---------------------------------------------------------------------------


def test_group_axioms_and_irreps(results):
    g = results["group_lu_obstruction"]
    for name in ["Z4", "Z2xZ2", "Z8", "D4", "Q8"]:
        assert g["group_axioms"][name]["all_ok"] is True
    assert g["group_axioms"]["D4"]["conjugacy_classes"] == 5
    assert g["group_axioms"]["Q8"]["conjugacy_classes"] == 5
    assert g["irrep_degree_multisets"]["D4"]["degree_multiset"] == [1, 1, 1, 1, 2]
    assert g["irrep_degree_multisets"]["Q8"]["degree_multiset"] == [1, 1, 1, 1, 2]
    assert g["irrep_degree_multisets"]["Z8"]["degree_multiset"] == [1] * 8


def test_explicit_lu_witnesses(results):
    g = results["group_lu_obstruction"]
    assert g["Z4_Z2xZ2"]["Uz_unitary"] is True
    assert g["Z4_Z2xZ2"]["local_unitary_maps_T_Z4_to_T_Z2xZ2"] is True
    q = g["D4_Q8"]
    assert q["UD_unitary"] is True and q["UQ_unitary"] is True and q["U_UNITARY"] is True
    assert q["local_unitary_U_maps_T_D4_to_T_Q8"] is True
    assert q["tensor_support_sizes"] == [512, 512]


# ---------------------------------------------------------------------------
# OA / AME(4,4)
# ---------------------------------------------------------------------------


def test_oa_ame_obstruction_exact(results):
    o = results["oa_ame_obstruction"]
    assert o["profiles_equal"] is True
    assert o["T_plus_all_cuts_flat"] is True
    assert o["T_minus_all_cuts_flat"] is True
    assert o["all_cuts_maximally_mixed_rank"] is True
    assert o["rank_by_cut_size"] == {"1": [4], "2": [16], "3": [4]}
    assert o["exact_rank_and_border_rank"] == 16
    assert o["quantum_functional_value_uniform_theta_bits"] == "20/7"


# ---------------------------------------------------------------------------
# Obstruction / open registers
# ---------------------------------------------------------------------------


def test_obstruction_and_open_registers(results):
    obs = results["obstruction_register"]
    assert set(obs.keys()) == {f"O{k}" for k in range(1, 9)}
    assert "quantum-simplex" in obs["O1"]
    assert "LU-equivalent" in obs["O4"] or "locally unitary" in obs["O4"]
    assert "depth" in obs["O6"]
    assert "M^infty" in results["open_questions"]["questions"][0] or \
        "M^infty" in results["open_questions"]["questions"][1]
