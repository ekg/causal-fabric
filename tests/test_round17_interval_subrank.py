"""Tests for Round-17 Wave-5 lane `interval_subrank`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_interval_subrank import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_interval_subrank"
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
    assert RESULTS["lane"] == "round17_interval_subrank"
    assert RESULTS["owner"] == "round17-interval-subrank"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17INTV-"
    assert RESULTS["command"] == "python3 -m experiments.round17_interval_subrank.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_interval_subrank.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_interval_subrank.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 12
    assert MANIFEST["claim_count"] == 15
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 15
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == f"{int(r[0]):02d}"
        assert r[7] == "round17-interval-subrank"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_interval_subrank/core.py",
                "experiments/round17_interval_subrank/sections.py",
                "experiments/round17_interval_subrank/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_interval_subrank/core.py",
                "experiments/round17_interval_subrank/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_checks_and_summary():
    assert RESULTS["summary"]["check_count"] == 12
    assert RESULTS["summary"]["check_failures"] == 0
    assert RESULTS["summary"]["failed_checks"] == []
    assert RESULTS["summary"]["ok"] is True
    assert len(RESULTS["checks"]) == 12
    names = [c["name"] for c in RESULTS["checks"]]
    assert names == [
        "sources_and_status",
        "tensor_catalog",
        "endpoint_bounds",
        "box_restrictions",
        "exact_intervals",
        "algebra_multiplication",
        "tensor_powers",
        "quantum_functionals",
        "pair_interval_table",
        "d4_q8_lu",
        "no_go_and_reductions",
        "open_ledger",
    ]
    for c in RESULTS["checks"]:
        assert c["ok"] is True, c["name"]


def test_catalog_profiles_and_pairs():
    tensors = RESULTS["definitions"]["tensor_catalog"]["tensors"]
    assert len(tensors) == 16
    assert tensors["Delta_3"]["summary"]["ranks"] == [3, 3, 3]
    assert tensors["Delta_4"]["summary"]["ranks"] == [4, 4, 4]
    assert tensors["M_2"]["summary"]["ranks"] == [4, 4, 4]
    assert tensors["U_3"]["summary"]["ranks"] == [3, 3, 3]
    assert tensors["OA_plus"]["summary"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert tensors["OA_minus"]["summary"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert tensors["T_trivial"]["summary"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert tensors["T_pauli"]["summary"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert tensors["T_rect"]["summary"]["ranks"] == [2, 2, 4, 2, 4, 2, 2]
    assert tensors["T_rect"]["summary"]["flat"] == [True, False, False, True, False, True, True]
    assert tensors["T1_m1"]["summary"]["ranks"] == [8, 8, 8, 2, 4, 4, 4]
    assert tensors["T2_m1"]["summary"]["ranks"] == [8, 8, 8, 2, 4, 4, 4]
    assert tensors["T1_m2"]["summary"]["ranks"] == [16, 16, 16, 4, 8, 8, 8, 2, 8, 8, 8, 2, 4, 4, 4]
    assert tensors["T2_m2"]["summary"]["ranks"] == [16, 16, 16, 4, 8, 8, 8, 2, 8, 8, 8, 2, 4, 4, 4]
    assert tensors["D4"]["summary"]["ranks"] == [8, 8, 20, 8, 8, 8, 8]
    assert tensors["Q8"]["summary"]["ranks"] == [8, 8, 20, 8, 8, 8, 8]
    pairs = RESULTS["definitions"]["tensor_catalog"]["pair_matching"]["pairs"]
    assert len(pairs) == 8
    for p in pairs:
        assert p["profile_equal"] is True, p["pair"]
        assert p["balanced_A"] is True and p["balanced_B"] is True, p["pair"]


def test_box_restrictions_and_interval_bounds():
    box = RESULTS["definitions"]["box_restrictions"]
    assert box["all_ok"] is True
    assert len(box["certificates"]) == 11
    by_tensor = {c["tensor"]: c for c in box["certificates"]}
    assert by_tensor["M_2"]["r"] == 2
    assert by_tensor["M_2"]["diagonal_coefficients"] == ["1", "1"]
    assert by_tensor["OA_minus"]["diagonal_coefficients"] == ["-1", "1"]
    assert by_tensor["T_pauli"]["diagonal_coefficients"] == ["1", "1"]
    intervals = {r["tensor"]: r for r in RESULTS["definitions"]["exact_intervals"]["rows"]}
    assert intervals["Delta_3"]["Q_tilde"]["lower"] == 3
    assert intervals["Delta_4"]["Q_tilde"]["upper"] == 4
    assert intervals["M_2"]["Q_tilde"]["exact"] is True
    assert intervals["M_2"]["Q_tilde"]["lower"] == 4
    assert intervals["M_2"]["R_tilde"]["upper"] == "2^omega"
    assert intervals["U_3"]["Q_tilde"]["exact"] is True
    assert intervals["U_3"]["R_tilde"]["upper"] == "3931/1000"
    for name in ("OA_plus", "OA_minus", "T_trivial", "T_pauli"):
        assert intervals[name]["Q_tilde"]["lower"] == 2
        assert intervals[name]["Q_tilde"]["upper"] == 4
        assert intervals[name]["Q_tilde"]["exact"] is False
        assert intervals[name]["R_tilde"]["exact"] is True
        assert intervals[name]["R_tilde"]["lower"] == 16
        assert intervals[name]["single_copy_Q_bounds"]["upper"] == 3
    for name in ("T_rect", "T_rect_conj"):
        assert intervals[name]["Q_tilde"]["lower"] == 1
        assert intervals[name]["Q_tilde"]["upper"] == 2
        assert intervals[name]["R_tilde"]["exact"] is True
        assert intervals[name]["R_tilde"]["lower"] == 4
        assert intervals[name]["single_copy_Q_bounds"]["exact"] is True
        assert intervals[name]["single_copy_Q_bounds"]["lower"] == 1
    assert intervals["T1_m1"]["Q_tilde"]["exact"] is True
    assert intervals["T1_m1"]["Q_tilde"]["lower"] == 2
    assert intervals["T1_m1"]["R_tilde"]["lower"] == 8
    assert intervals["T1_m1"]["R_tilde"]["upper"] == "2^(omega+1)"
    assert intervals["T2_m1"]["R_tilde"]["exact"] is True
    assert intervals["T2_m1"]["R_tilde"]["lower"] == 8
    assert intervals["T1_m2"]["R_tilde"]["upper"] == "2^(omega+2)"
    assert intervals["T2_m2"]["R_tilde"]["lower"] == 16
    assert intervals["D4"]["Q_tilde"]["lower"] == 2
    assert intervals["D4"]["Q_tilde"]["upper"] == 8
    assert intervals["D4"]["R_tilde"]["lower"] == 20
    assert intervals["D4"]["R_tilde"]["upper"] == 512


def test_algebra_multiplication_and_tensor_powers():
    alg = RESULTS["definitions"]["algebra_multiplication"]
    assert alg["ok"] is True
    assert alg["fourier_identity"]["verified"] is True
    assert alg["fourier_identity"]["F_invertible"] is True
    assert alg["pauli_identity"]["verified"] is True
    assert alg["pauli_identity"]["P_and_S_invertible"] is True
    assert alg["strassen7_M2_decomposition"]["verified_reconstructs_M2"] is True
    assert alg["strassen7_M2_decomposition"]["term_count"] == 7
    assert alg["contraction_T_to_algebra"]["trivial"]["contraction_equals_iota_A"] is True
    assert alg["contraction_T_to_algebra"]["pauli"]["contraction_equals_iota_A"] is True
    assert alg["algebra_profiles"]["A_trivial"]["ranks"] == [4, 4, 4]
    assert alg["algebra_profiles"]["A_pauli"]["ranks"] == [4, 4, 4]
    powers = RESULTS["definitions"]["tensor_powers"]
    assert powers["ok"] is True
    fc = powers["finite_checks"]
    assert fc["T_rect_power2"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert fc["T_rect_power2"]["R_of_square_equals_16"] is True
    assert fc["T1_m1_power2"]["ranks"] == [64, 64, 64, 4, 16, 16, 16]
    assert fc["T1_m1_power2"]["Q_of_square_equals_4"] is True
    assert fc["T2_m1_power2"]["ranks"] == [64, 64, 64, 4, 16, 16, 16]
    assert fc["T2_m1_power2"]["R_of_square_equals_64"] is True
    assert fc["T2_m1_power2"]["Q_of_square_equals_4"] is True


def test_quantum_functionals_and_pair_table():
    q = RESULTS["definitions"]["quantum_functionals"]
    assert q["ok"] is True
    rows = {r["tensor"]: r for r in q["rows"]}
    assert rows["Delta_3"]["min_singleton_value"] == 3
    assert rows["OA_plus"]["min_singleton_value"] == 4
    assert rows["OA_plus"]["max_singleton_value"] == 4
    assert rows["OA_plus"]["min_equals_min_cut_rank"] is True
    assert rows["OA_plus"]["max_equals_max_cut_rank"] is False
    assert rows["T_rect"]["min_singleton_value"] == 2
    assert rows["T1_m1"]["min_singleton_value"] == 2
    assert rows["T1_m1"]["max_singleton_value"] == 8
    assert rows["T1_m1"]["max_equals_max_cut_rank"] is True
    assert rows["D4"]["min_singleton_value"] == 8
    assert rows["D4"]["max_equals_max_cut_rank"] is False
    assert all(v["singleton_quantum_values_equal"] for v in q["pair_checks"].values())
    pt = RESULTS["definitions"]["pair_interval_table"]
    assert pt["any_pair_endpoint_difference_proved"] is False
    assert len(pt["table"]) == 7
    by_pair = {r["pair"]: r for r in pt["table"]}
    assert by_pair["Delta_4_vs_M_2"]["endpoint_difference_condition"] == "omega > 2"
    assert "R~(U_3) > 3" in by_pair["Delta_3_vs_U_3"]["endpoint_difference_condition"]
    assert "Q~(OA_plus) != Q~(OA_minus)" in by_pair["OA_plus_vs_OA_minus"]["endpoint_difference_condition"]
    assert "omega > 2" in by_pair["T1_m_vs_T2_m"]["endpoint_difference_condition"]
    red = by_pair["T1_m_vs_T2_m"]["reduction"]
    assert ("omega > 2" in red) or ("omega>2" in red)
    assert "conjugation invariance" in by_pair["Rectangle_conjugate_pair"]["endpoint_difference_condition"]
    assert "local-unitary equivalence" in by_pair["D4_vs_Q8"]["endpoint_difference_condition"]


def test_d4_q8_lu_and_no_go_and_sources():
    lu = RESULTS["definitions"]["d4_q8_lu"]
    assert lu["ok"] is True
    assert lu["entry_count"] == 512
    assert lu["unitary_D4"] is True and lu["unitary_Q8"] is True and lu["unitary_W"] is True
    assert lu["maps_D4_to_Q8_on_all_entries"] is True
    ng = RESULTS["definitions"]["endpoint_criterion_and_no_go"]
    assert len(ng["statements"]) == 5
    assert ng["checks"]["all_pairs_matched_balanced"] is True
    assert ng["checks"]["OA_twisted_R_tilde_exact_16"] is True
    assert ng["checks"]["T1_T2_Q_tilde_exact_2"] is True
    ledger = RESULTS["definitions"]["open_ledger"]
    assert any("omega > 2" in s for s in ledger["open_problems"])
    assert any("R~(U_3) > 3" in s for s in ledger["open_problems"])
    assert any("Q~(OA_plus)" in s for s in ledger["open_problems"])
    assert len(ledger["honest_negatives"]) >= 4
    src = RESULTS["definitions"]["sources_and_status"]
    assert src["startup_web_search"]["performed_before_any_lane_file_edit"] is True
    assert "my0dsm8qy95l20" in src["startup_web_search"]["response_ids"]
    assert "my0dslvytcyq0z" in src["startup_web_search"]["response_ids"]
    text = json.dumps(src)
    assert "https://arxiv.org/abs/2611.34664" in text
    assert "https://arxiv.org/abs/1709.07851" in text
    assert "https://arxiv.org/abs/2604.18283" in text
    assert "https://arxiv.org/abs/2605.21738" in text
    assert "https://arxiv.org/abs/2604.01386" in text
    assert "https://arxiv.org/abs/2601.21553" in text
    assert "Theorem 1.1" in text
    assert "Proposition 1.6" in text
    assert "Theorem 3.30" in text
    assert "Corollary 3.31" in text
    notes = (LANE / "notes.md").read_text()
    assert "my0dsm8qy95l20" in notes
    assert "Theorem 1" in notes and "Theorem 8" in notes
    assert "omega" in notes and "R~(U_3)" in notes
    assert "No unconditional" in notes or "no unconditional" in notes


def test_core_direct_recomputations():
    # box restriction direct
    T = core.oa_tensor(True)
    cert = core.box_restriction_certificate(T, (4, 4, 4, 4), [[0, 1], [0, 2], [0, 3], [0, 2]])
    assert cert["ok"] is True
    assert cert["diagonal_coefficients"] == ["-1", "1"]
    # twisted pair exact profiles direct
    for kind in ("trivial", "pauli"):
        Tt = core.twisted_tensor(kind)
        P = core.tensor_profile(Tt, (4, 4, 4, 4))
        assert [x["rank"] for x in P["cuts"]] == [4, 4, 16, 4, 16, 4, 4]
        assert P["balanced"] is True and P["all_cuts_flat"] is True
    # rectangle non-flat direct
    Tr = core.rect_tensor(False)
    Pr = core.tensor_profile(Tr, (2, 2, 2, 2))
    assert [x["rank"] for x in Pr["cuts"]] == [2, 2, 4, 2, 4, 2, 2]
    assert [x["flat"] for x in Pr["cuts"]] == [True, False, False, True, False, True, True]
    # T1/T2 boxes direct for m=2
    T1, d1 = core.t1_family(2)
    cert1 = core.box_restriction_certificate(T1, d1, [[0, 15], [0, 3], [0, 3], [0, 1], [0, 1]])
    assert cert1["ok"] is True and cert1["r"] == 2
    T2, d2 = core.t2_family(2)
    cert2 = core.box_restriction_certificate(T2, d2, [[0, 7], [0, 1], [0, 1], [0, 1], [0, 1]])
    assert cert2["ok"] is True and cert2["r"] == 2
    # algebra identities direct
    F = core.fourier_hadamard_4()
    img = core.apply_local_maps(core.algebra_tensor("trivial"), (4, 4, 4), [F, F, F])
    assert core.t_equal(img, {(i, i, i): core.qi(16) for i in range(4)})
    P = core.pauli_change_matrix()
    S = core.leg3_swap_matrix()
    imgP = core.apply_local_maps(core.matrix_mult_2(), (4, 4, 4), [P, P, core.qi_matmul(P, S)])
    assert core.t_equal(imgP, {k: core.q_add(v, v) for k, v in core.algebra_tensor("pauli").items()})
    # Strassen 7-term direct
    terms = core.strassen7_decomposition()
    recon = {}
    for av, bv, cv in terms:
        for ia, va in av.items():
            for ib, vb in bv.items():
                for ic, vc in cv.items():
                    key = (ia, ib, ic)
                    recon[key] = recon.get(key, 0) + va * vb * vc
    recon = {k: v for k, v in recon.items() if v != 0}
    assert recon == {k: int(v[0]) for k, v in core.matrix_mult_2().items()}
    # D4/Q8 unitary direct
    cert_lu = core.d4_q8_lu_certificate()
    assert cert_lu["ok"] is True
    # tensor square direct
    sq, sqd = core.tensor_power(Tr, (2, 2, 2, 2), 2)
    Psq = core.tensor_profile(sq, sqd)
    assert [x["rank"] for x in Psq["cuts"]] == [4, 4, 16, 4, 16, 4, 4]
    assert Psq["max_cut_rank"] == 16 == Psq["support_size"]
