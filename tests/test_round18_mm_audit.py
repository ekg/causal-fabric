"""Tests for the Round-18 independent audit lane `round18_mm_audit`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_mm_audit import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_mm_audit"
RESULTS = json.loads((LANE / "data" / "results.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))
REBUILT = run_all.build_results()
REBUILT_BLOB = (json.dumps(REBUILT, sort_keys=True, indent=2) + "\n").encode("utf-8")


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_mm_audit"
    assert RESULTS["owner"] == "round18-mm-audit"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18MMA-"
    assert RESULTS["command"] == "python3 -m experiments.round18_mm_audit.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_mm_audit.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 20
    assert MANIFEST["target_lane"] == "round18_mm_connection"
    assert MANIFEST["target_results_sha256"] == RESULTS["target_snapshot"]["results_sha256"]
    assert hashlib.sha256(REBUILT_BLOB).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 20
    allowed = {"confirmed", "qualified", "refuted", "open"}
    seen = set()
    for idx, r in enumerate(rows[1:], start=1):
        assert len(r) == 9, r[0]
        assert r[0] == "R18MMA-%02d" % idx
        assert r[0] not in seen
        seen.add(r[0])
        assert r[2] in allowed, r
        assert r[7] == "round18-mm-audit"
        assert r[8] == "18"
        assert all(cell.strip() for cell in r)
    statuses = [r[2] for r in rows[1:]]
    assert statuses.count("refuted") == 1   # R18MMA-06 novelty only


def test_hygiene_no_float_no_clock_no_sibling_no_target_imports():
    assert not _has_float(RESULTS)
    banned = ["numpy", "scipy", "import random", "import time", "datetime",
              "float(", "math.sqrt", "math.log"]
    for rel in ["experiments/round18_mm_audit/core.py",
                "experiments/round18_mm_audit/sections.py",
                "experiments/round18_mm_audit/run_all.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        for b in banned:
            assert b not in text, (rel, b)
    for rel in ["experiments/round18_mm_audit/core.py",
                "experiments/round18_mm_audit/sections.py",
                "experiments/round18_mm_audit/run_all.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        for forbidden in ["import experiments", "from experiments",
                          "experiments.round17_", "experiments.round18_mm_connection"]:
            assert forbidden not in text, (rel, forbidden)
        for ln in text.splitlines():
            s = ln.strip()
            if s.startswith(("import ", "from ")):
                assert "round18_mm_connection" not in s, (rel, s)
                assert "round17_" not in s, (rel, s)
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 24
    assert len({c["name"] for c in checks}) == len(checks)
    assert all(c["ok"] for c in checks), [c["name"] for c in checks if not c["ok"]]
    assert RESULTS["summary"]["checks_passed"] == 24
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_identities_and_slice_space_recomputed():
    M2, d2 = core.matrix_mult(2)
    C3, dC3, _, _, _ = core.graph_tensor([(0, 1), (1, 2), (2, 0)], 2)
    swap = [0, 2, 1, 3]
    mapped = {(swap[k[0]], k[1], k[2]): v for k, v in C3.items()}
    assert mapped == M2 and dC3 == d2
    C4, dC4, _, _, _ = core.graph_tensor([(0, 1), (1, 2), (2, 3), (3, 0)], 2)
    PK4, dPK4 = core.prior_K4_label_tensor()
    mapped4 = {(swap[k[0]], k[1], k[2], k[3]): v for k, v in C4.items()}
    assert mapped4 == PK4 and dC4 == dPK4
    assert dC4 == dPK4
    M4, dM4 = core.matrix_mult(4)
    SQ, dSQ = core.tensor_product(M2, d2, M2, d2)

    def kron_map(lab):
        a1, a2 = divmod(lab, 4)
        i1, j1 = divmod(a1, 2)
        i2, j2 = divmod(a2, 2)
        return 4 * (2 * i1 + i2) + (2 * j1 + j2)

    assert {tuple(kron_map(x) for x in key): v for key, v in SQ.items()} == M4
    assert dSQ == dM4 == (16, 16, 16)
    sl = core.symbolic_slice_block_identity()
    assert sl["symbolic_block_identity"]
    assert sl["basis_slice_ranks"] == [2, 2, 2, 2]
    assert sl["rank_formula_samples_ok"]
    assert sl["no_rank_one_in_slice_space"]
    assert RESULTS["audit"]["slice_space"]["R_M2_ge_5"] is True
    assert RESULTS["audit"]["q_m2"]["proof_all_steps_checked"] is True


def test_q_m2_certificates_and_finite_searches():
    M2, d2 = core.matrix_mult(2)
    box = core.box_restriction_certificate(M2, d2, [[0, 1], [0, 3], [0, 2]])
    assert box["certified"] and box["r"] == 2
    assert box["terms"] == [[0, 0, 0], [1, 3, 2]]
    assert core.explicit_box_restriction(M2, d2, [[0, 1], [0, 3], [0, 2]]) == core.unit_tensor(2, 3)[0]
    mb = core.monomial_box_search(M2, d2, cap=20000)
    assert mb["exhaustive"] and mb["checked"] == 3375
    assert mb["best_r"] == 2 and mb["best_count"] == 16
    ff = RESULTS["audit"]["q_m2"]["finite_field_search"]
    assert ff["gf2_full"]["triples_tested"] == 3375 and ff["gf2_full"]["hits_subrank3"] == 0
    assert ff["gf3_full"]["triples_tested"] == 64000 and ff["gf3_full"]["hits_subrank3"] == 0
    assert ff["gf5_symmetry_reduced"]["triples_tested"] == 48672
    assert ff["gf5_symmetry_reduced"]["hits_subrank3"] == 0
    assert ff["symmetry_certificate"]["symmetry_identity_holds"]
    assert all(o["two_orbit_transitivity_constructive"] and o["counts_match"]
               for o in ff["two_orbit_certificates"])
    # fast independent GF(2) rerun
    r2 = core.ff_search(2, full=True)
    assert r2["triples_tested"] == 3375 and r2["hits_subrank3"] == 0
    # literature resolution recorded
    res = RESULTS["audit"]["q_m2"]["literature_resolution"]
    assert "1809.08185" in res["clvw20"] and "Proposition 15" in res["clvw20"]
    assert RESULTS["audit"]["q_m2"]["verdict_value"] == "confirmed"
    assert RESULTS["audit"]["q_m2"]["verdict_novelty"] == "refuted"


def test_strassen_rect_omega_nonmultiplicativity():
    M2, _ = core.matrix_mult(2)
    assert core.strassen_tensor() == M2
    rect = core.rectangular_factorization()
    assert rect["equal_to_M2_after_party2_swap"]
    assert rect["product_dims"] == [4, 4, 4] and rect["product_support"] == 8
    assert rect["factor_dims"] == [[2, 1, 2], [2, 2, 1], [1, 2, 2]]
    assert rect["factor_min_dims"] == [1, 1, 1]
    om = core.omega_certificates()
    assert om["omega_upper_input"] == "2371552/1000000"
    assert om["omega_upper_simplified"] == "74111/31250"
    assert om["omega_upper_simplified"] == str(Fraction(2371552, 1000000))
    assert Fraction(om["omega_upper_simplified"]) < 3
    assert om["two_pow_omega_lt_8"] and om["ope26_lt_vvwxz"]
    assert om["omega_2026_ope26_upper"] == "9/4"
    nm = core.nonmultiplicativity_arithmetic()
    assert all(nm[k] for k in ["Q_fails_multiplicativity",
                               "Q_tilde_fails_multiplicativity",
                               "R_fails_multiplicativity",
                               "R_tilde_fails_multiplicativity"])
    sep = core.separation_arithmetic()
    assert sep["GP8_perimeter_identity"] and sep["W3_Q_tilde_cube"] == "27/4"
    assert sep["W3_Q_tilde_cube_lt_8"] and sep["Y3_disjoint_M2"]


def test_profiles_group_axioms_padding_graphs():
    aud = RESULTS["audit"]
    cat = aud["catalog"]["catalog"]
    assert cat["M2"]["flattening_ranks"] == [4, 4, 4]
    assert cat["Delta4"]["flattening_ranks"] == [4, 4, 4]
    assert cat["K4"]["flattening_ranks"] == [4, 4, 16, 4, 4, 4, 4]
    assert cat["OA_plus"]["flattening_ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert cat["OA_minus"]["flattening_ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert cat["T_trivial"]["flattening_ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert cat["T_pauli"]["flattening_ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert cat["D4"]["flattening_ranks"] == [8, 8, 20, 8, 8, 8, 8]
    assert cat["Q8"]["flattening_ranks"] == [8, 8, 20, 8, 8, 8, 8]
    assert aud["catalog"]["D4_axioms"]["ok"] and aud["catalog"]["Q8_axioms"]["ok"]
    assert aud["catalog"]["D4_mask5"]["flat"] is False
    assert aud["catalog"]["Q8_mask5"]["flat"] is False
    # recompute D4 tensor profile independently
    T4, d4g = core.group_tensor(core.group_d4())
    assert core.flattening_ranks(T4, d4g) == [8, 8, 20, 8, 8, 8, 8]
    assert core.cut_flatness(T4, d4g, 5)["flat"] is False
    assert aud["spectral_gp"]["party_padding"]["profile_M2_padded"] == [4, 4, 4, 1, 4, 4, 4]
    assert aud["spectral_gp"]["party_padding"]["profile_Delta4_padded"] == [4, 4, 4, 1, 4, 4, 4]
    assert aud["spectral_gp"]["party_padding"]["support_M2_padded"] == 8
    assert aud["spectral_gp"]["party_padding"]["support_Delta4_padded"] == 4
    assert aud["spectral_gp"]["class_k"]["class_k_blind"]
    assert aud["spectral_gp"]["gp8"]["e_ab_each_pair"] == "2/3"
    assert aud["spectral_gp"]["gp8"]["perimeter_sum"] == "2"
    g = core.graph_catalog()
    assert set(g) == {"C3", "C4", "C5", "K4_complete", "P4_path", "K13_star"}
    assert all(v["cut_rank_formula_ok"] for v in g.values())
    assert g["C4"]["bipartite"] and g["C4"]["R_tilde"] == 16
    assert g["C3"]["R_tilde"] == "2^omega"
    assert aud["graphs"]["bipartite_graphs"] == ["C4", "K13_star", "P4_path"]


def test_target_reconciliation_verdicts_discrepancies_literature():
    snap = RESULTS["target_snapshot"]
    assert snap["results_hash_matches_manifest"] is True
    assert snap["all_source_hashes_match_manifest"] is True
    assert snap["check_count"] == 22 and snap["checks_passed"] == 22
    assert snap["claim_count"] == 18
    # target results file on disk still matches the audited snapshot (read-only)
    tpath = ROOT / "experiments" / "round18_mm_connection" / "data" / "results.json"
    assert hashlib.sha256(tpath.read_bytes()).hexdigest() == snap["results_sha256"]
    recon = RESULTS["audit"]["reconciliation"]
    assert recon["all_match"] is True and recon["count"] >= 60
    verdicts = RESULTS["verdict_ledger"]
    assert len(verdicts) == 22
    counts = RESULTS["verdict_counts"]
    assert counts.get("refuted") == 1 and counts.get("confirmed", 0) >= 12
    v06 = [v for v in verdicts if v["id"] == "V06"][0]
    assert v06["verdict"] == "refuted" and "CLVW20" in v06["basis"]
    disc = RESULTS["discrepancy_register"]
    ids = [d["id"] for d in disc]
    assert ids[0] == "D01" and len(disc) >= 13
    assert any(d["id"] == "D01" and d["severity"] == "major" for d in disc)
    assert any(d["id"] == "D10" for d in disc)
    lit = {e["key"]: e for e in RESULTS["literature"]}
    for k in ["CLVW20", "KMZ20", "CVZ_GRAPH", "VC17", "CVZ23", "VZ26",
              "VVWXZ24", "ALMAN_LI26", "LANDSBERG06"]:
        assert k in lit and lit[k]["verified"] is True, k
    assert lit["VENGROVSKI26"]["verified"] is False
    assert "EAI_AGAIN" in lit["VENGROVSKI26"]["evidence"] or "DNS" in lit["VENGROVSKI26"]["evidence"]
    assert RESULTS["open_items"] and RESULTS["honest_negatives"]
    # sibling evidence for the Q(T_pauli) staleness discrepancy
    sib = RESULTS["sibling_text_evidence"]
    assert any(v["present"] for k, v in sib.items() if "committed sibling notes claim Q(T_pauli)=2" in k)
    assert any(v["present"] for k, v in sib.items() if "committed sibling claims still record [2,3]" in k)
