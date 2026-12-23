"""Tests for Round-17 Wave-7 lane `round17_k4_subrank`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_k4_subrank import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_k4_subrank"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_k4_subrank"
    assert RESULTS["owner"] == "round17-k4-subrank"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17K4-"
    assert RESULTS["command"] == "python3 -m experiments.round17_k4_subrank.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_k4_subrank.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_k4_subrank.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 18
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 18
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == "%02d" % int(r[0])
        assert r[7] == "round17-k4-subrank"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_k4_subrank/core.py",
                "experiments/round17_k4_subrank/sections.py",
                "experiments/round17_k4_subrank/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_k4_subrank/core.py",
                "experiments/round17_k4_subrank/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 33
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_structural_identification_recomputed():
    K4 = core.k4_tensor()
    G4 = core.cvz_graph_tensor_cycle4()
    def _swap0(T):
        return {(2 * (k[0] % 2) + (k[0] // 2),) + k[1:]: v for k, v in T.items()}
    assert _swap0(G4) == K4
    assert RESULTS["structural"]["k4_equals_T2_up_to_local_bit_swap_party0"] is True
    assert len(K4) == 16
    assert core.flattening_ranks(K4) == [4, 4, 16, 4, 4, 4, 4]
    # exact Kronecker label isomorphism K_4^{x2} -> K^{(4)}
    iso = core.k4square_label_map(2)
    assert sorted(iso) == list(range(16))
    pow2, dims2 = core.k_power(2)
    permuted = {tuple(iso[x] for x in key): val for key, val in pow2.items()}
    assert permuted == core.k_general(4)
    assert dims2 == (16, 16, 16, 16)
    assert len(pow2) == 256
    # K^{(N)} profile for N = 2 and 4
    for N in (2, 4):
        prof = core.flattening_profile(core.k_general(N))
        assert prof["ranks"] == [N * N, N * N, N ** 4, N * N, N * N, N * N, N * N]
        assert prof["support"] == N ** 4


def test_box_certificates_recomputed():
    K4 = core.k4_tensor()
    cert = core.box_restriction_certificate(K4, (4, 4, 4, 4), core.BOX_K4_POWER1)
    assert cert["r"] == 2 and cert["certified"]
    for kind in ("trivial", "pauli"):
        T = core.twisted_tensor(kind)
        cert = core.box_restriction_certificate(T, (4, 4, 4, 4),
                                                [[0, 1], [0, 2], [0, 3], [0, 3]])
        assert cert["r"] == 2 and cert["certified"]
        sq, dd = core.t_square(T, (4, 4, 4, 4))
        cert2 = core.box_restriction_certificate(sq, dd, core.BOX_TWISTED_POWER2)
        assert cert2["r"] == 5 and cert2["certified"]
    for sign_minus in (False, True):
        OA = core.oa_tensor(sign_minus)
        cert = core.box_restriction_certificate(
            OA, (4, 4, 4, 4), [[0, 1, 2], [0, 1, 2], [1, 2, 3], [0, 1, 3]])
        assert cert["r"] == 3 and cert["certified"]
    # <5>_4 <= K_4^{otimes 2} in the tensor-square labelling
    pow2, dims2 = core.k_power(2)
    subs = core.transfer_subsets_along_labels(core.BOX_K4_POWER2, core.k4square_label_map(2))
    cert = core.box_restriction_certificate(pow2, dims2, subs)
    assert cert["r"] == 5 and cert["certified"]
    assert cert["diagonal_coefficients"] == ["1"] * 5
    # <N+1>_4 and <N + floor(N/4)>_4 <= K^{(N)}
    for N in (4, 5, 8):
        K = core.k_general(N)
        c1 = core.box_restriction_certificate(
            K, (N * N,) * 4, core.family_to_subsets(N, core.cycle_box_families(N)))
        assert c1["r"] == N + 1 and c1["certified"]
        c2 = core.box_restriction_certificate(
            K, (N * N,) * 4,
            core.family_to_subsets(N, core.disjoint_cycle_box_families(N)))
        assert c2["r"] == N + N // 4 and c2["certified"]


def test_slice_delta_certificates_recomputed():
    d = core.delta_slice_certificate(2, [[(0, 0), (0, 1)], [(0, 0), (1, 1)],
                                         [(0, 0), (1, 1)], [(0, 0), (1, 0)]])
    assert d["delta_certified"] and d["r"] == 2
    assert d["family_ranks"] == [2, 2, 2, 2]
    for N in (4, 5):
        d = core.delta_slice_certificate(N, core.cycle_box_families(N))
        assert d["delta_certified"] and d["r"] == N + 1
        assert d["family_ranks"] == [N + 1] * 4


def test_tightness_and_stabilizer_recomputed():
    K4 = core.k4_tensor()
    cert = core.tightness_explicit_certificate(K4, core.K4_TIGHT_MAPS)
    assert cert["certified"]
    rep = core.tightness_report(K4)
    assert rep["tight_in_standard_basis_possible"] is True
    for T in (core.twisted_tensor("trivial"), core.twisted_tensor("pauli"),
              core.oa_tensor(False), core.oa_tensor(True)):
        rep = core.tightness_report(T)
        assert rep["tight_in_standard_basis_possible"] is False
    dims = {name: core.stabilizer_lie_dim(T)["stabilizer_dim"]
            for name, T in [("K_4", K4), ("T_trivial", core.twisted_tensor("trivial")),
                            ("T_pauli", core.twisted_tensor("pauli")),
                            ("OA_plus", core.oa_tensor(False)),
                            ("OA_minus", core.oa_tensor(True))]}
    assert dims == {"K_4": 15, "T_trivial": 9, "T_pauli": 9,
                    "OA_plus": 3, "OA_minus": 3}


def test_wedderburn_and_six_restriction_recomputed():
    for M, chars, irreps in [
        (core.group_d4(), core.d4_chars(),
         [core.d4_irrep(g) for g in range(8)]),
        (core.group_q8(), core.q8_chars(),
         [core.q8_irrep(g, core._quaternion_labeling(core.group_q8()))
          for g in range(8)]),
    ]:
        assert core.group_axioms(M)["ok"]
        rep = core.group_representation_check(M, irreps, chars)
        assert rep["irrep_homomorphism"] and rep["character_homomorphisms"]
        assert rep["irrep_span_rank"] == 4 and rep["schur_orthogonality"]
        Phi = core.wedderburn_matrix(chars, irreps)
        T = core.group_tensor(M)
        blk = core.wedderburn_block_report(T, Phi)
        assert blk["phi_rank"] == 8
        assert blk["char_block_is_512_unit4"] and blk["matrix_block_is_64_K4"]
        assert blk["mixed_nonzero"] == 0 and blk["total_nonzero"] == 20
        six = core.six_restriction_certificate(T, Phi)
        assert six["certified_lt6_restriction"]
        assert six["diagonal_coefficients"] == ["512"] * 4 + ["64"] * 2
        assert core.flattening_ranks(T) == [8, 8, 20, 8, 8, 8, 8]


def test_fourier_identities_recomputed():
    rep = core.fourier_identity_checks()
    assert rep["self_duality_16x"] is True
    assert rep["correlation_of_characters"] is True
    assert all(RESULTS["subrank_theorem"]["fourier_identity_checks"].values())


def test_linear_algebra_lemmas_recomputed():
    assert core.determinant_form_rank()["rank"] == 4
    assert core.determinant_form_rank()["nondegenerate"] is True
    syl = core.sylvester_rank_check()
    assert syl["rank_ZMWt"] >= syl["rank_Z"] + syl["rank_W"] - 4
    assert syl["rank_Z"] == 3 and syl["rank_W"] == 3


def test_endpoints_and_pair_ledger_entries():
    ep = RESULTS["endpoints"]
    assert ep["K4"]["Q_tilde_exact"] == 4
    assert ep["K4"]["R_tilde_exact"] == 16
    assert ep["K4"]["spectral_interval_exact"] == [4, 16]
    assert ep["D4_Q8"]["Q_tilde_exact"] == 8
    assert ep["D4_Q8"]["R_tilde_exact"] == 20
    assert ep["D4_Q8"]["spectral_interval_exact"] == [8, 20]
    assert ep["OA_pair"]["single_copy_Q"] == 3
    assert ep["twisted_pair"]["single_copy_Q"] == 2
    assert RESULTS["subrank_theorem"]["conclusion"]["Q_K4"] == 2
    assert RESULTS["subrank_theorem"]["conclusion"]["Q_T_trivial"] == 2
    assert RESULTS["subrank_theorem"]["conclusion"]["Q_T_pauli_interval"] == [2, 3]
    assert RESULTS["power_bounds"]["k4_power2_subrank_lower_bound"] == 5
    assert RESULTS["degeneration"]["consequences"]["border_subrank_K4"] == 2
    rows = RESULTS["pair_ledger"]["rows"]
    d4row = [r for r in rows if r["pair"] == "D4 / Q8"][0]
    assert d4row["Q_tilde"] == ["8", "8"] and d4row["R_tilde"] == ["20", "20"]
    assert RESULTS["pair_ledger"]["verdict"].startswith("No declared balanced")
    assert len(RESULTS["open_ledger"]["open"]) >= 5


def test_sources_recorded_with_versions():
    keys = [s["key"] for s in RESULTS["sources"]["primary"]]
    for k in ["CVZ_GRAPH", "VC17", "CVZ", "VZ26", "STR91", "STR88", "CGS23",
              "FLANDERS"]:
        assert k in keys
    blob = json.dumps(RESULTS["sources"])
    assert "1609.07476" in blob and "1603.03964" in blob and "1709.07851" in blob
    assert "2611.34664" in blob and "2212.01668" in blob
    assert "Theorem 1.1.37" in blob and "Theorem 1.1.31" in blob
    assert "Example 1.1.38" in blob
