"""Tests for Round-18 lane `round18_algebraic_restriction`."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_algebraic_restriction import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_algebraic_restriction"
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


def _ast_float_or_forbidden(path: Path):
    tree = ast.parse(path.read_text())
    floats = []
    bad_imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex)):
            floats.append(node.value)
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] in {"numpy", "scipy", "random", "time", "datetime", "math"}:
                    bad_imports.append(a.name)
        if isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if mod.split(".")[0] in {"numpy", "scipy", "random", "time", "datetime", "math"}:
                bad_imports.append(mod)
    return floats, bad_imports


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_algebraic_restriction"
    assert RESULTS["owner"] == "round18-algebraic-restriction"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18AR-"
    assert RESULTS["command"] == "python3 -m experiments.round18_algebraic_restriction.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_algebraic_restriction.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_algebraic_restriction.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 10
    assert MANIFEST["claim_count"] == 16
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]
    assert len(rebuilt) == MANIFEST["results_bytes"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 16
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0].startswith("R18AR-")
        assert r[7] == "round18-algebraic-restriction"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    assert "Fraction(" not in json.dumps(RESULTS)
    for rel in ["experiments/round18_algebraic_restriction/core.py",
                "experiments/round18_algebraic_restriction/sections.py",
                "experiments/round18_algebraic_restriction/run_all.py",
                "tests/test_round18_algebraic_restriction.py"]:
        floats, bad_imports = _ast_float_or_forbidden(ROOT / rel)
        assert not floats, rel
        assert not bad_imports, (rel, bad_imports)
    for rel in ["experiments/round18_algebraic_restriction/core.py",
                "experiments/round18_algebraic_restriction/sections.py",
                "experiments/round18_algebraic_restriction/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round18_algebraic_restriction/core.py",
                "experiments/round18_algebraic_restriction/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    notes = (LANE / "notes.md").read_text()
    assert "my0ynzh61gvrju" in notes
    assert "my0ynyyde35lyb" in notes
    assert "my0yof471vqti1" in notes
    assert "https://arxiv.org/abs/1709.07851" in notes
    assert "https://arxiv.org/abs/1405.1900" in notes
    assert "Frobenius" in notes and "Theorem 8" in notes


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 10
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["failed_checks"] == []


def test_group_cocycle_and_profiles_independent_recompute():
    for rec in core.RECORDS:
        assert core.verify_group_and_cocycle(rec)["ok"]
    # recompute profiles for selected records including both fields and d=9
    for key in ("T_C4_trivial", "T_F2_2_trivial", "T_F2_2_pauli",
                "T_D4_trivial", "T_Q8_trivial", "T_Z3_2_nondeg"):
        rec = core.RECORD_BY_KEY[key]
        d = rec["order"]
        rep = core.full_profile_report(rec)
        assert rep["canonical_ranks"] == [d, d, d * d, d, d * d, d, d]
        assert rep["all_cuts_flat"]
        assert rep["balanced"] and rep["concise"] and rep["connected"]
        assert rep["complement_reciprocity_consistent"]
    # all 12 records canonical ranks in committed results match formula
    for rec in core.RECORDS:
        d = rec["order"]
        assert RESULTS["profiles"][rec["key"]]["canonical_ranks"] == [d, d, d * d, d, d * d, d, d]
        assert RESULTS["profiles"][rec["key"]]["all_cuts_flat"] is True


def test_pt_rank_ledger_and_lu_limit():
    expected = {
        "T_C4_trivial": 4, "T_F2_2_trivial": 4, "T_F2_2_pauli": 16,
        "T_F2_3_trivial": 8, "T_F2_3_k1": 32,
        "T_D4_trivial": 20, "T_Q8_trivial": 20,
        "T_F2_4_trivial": 16, "T_F2_4_k1": 64, "T_F2_4_k2": 256,
        "T_Z3_2_trivial": 9, "T_Z3_2_nondeg": 81,
    }
    for key, rk in expected.items():
        rec = core.RECORD_BY_KEY[key]
        assert RESULTS["pt_invariants"]["per_record"][key]["pt_rank"] == rk
        if rec["abelian"]:
            assert core.pt_rank_abelian_block(rec)["pt_rank"] == rk
        if rec["order"] == 4 and rec["abelian"]:
            assert core.pt_rank_direct(rec) == rk
    assert RESULTS["pt_invariants"]["separated_pair_count"] == 11
    assert RESULTS["pt_invariants"]["unseparated_pair_count"] == 2
    sep = RESULTS["pt_invariants"]["separated_pairs_by_pt_rank"]
    assert len(sep) == 11 and all(p["pt_ranks"][0] != p["pt_ranks"][1] for p in sep)
    unsep = RESULTS["pt_invariants"]["unseparated_pairs_by_pt_rank"]
    assert {tuple(p["pair"]) for p in unsep} == {
        ("T_C4_trivial", "T_F2_2_trivial"), ("T_D4_trivial", "T_Q8_trivial")
    }
    # charpoly equality C4 / F2^2 trivial and difference from Pauli
    cp_t = RESULTS["pt_invariants"]["per_record"]["T_F2_2_trivial"]["pt_charpoly_descending_coeffs"]
    cp_c = RESULTS["pt_invariants"]["per_record"]["T_C4_trivial"]["pt_charpoly_descending_coeffs"]
    cp_p = RESULTS["pt_invariants"]["per_record"]["T_F2_2_pauli"]["pt_charpoly_descending_coeffs"]
    assert cp_t == cp_c and cp_p != cp_t
    # PT filter non-invariance
    filt = core.pt_filter_non_invariance_report()
    assert filt["base_pt_rank"] == 4 and filt["filtered_pt_rank_party2"] == 16
    assert filt["filtered_pt_rank_party3"] == 16
    assert filt["pt_rank_is_gl_invariant"] is False


def test_slice_determinant_and_factor_patterns():
    sym = core.symbolic_det_checks_d4()
    assert all(v["ok"] for v in sym.values())
    for rec in core.RECORDS:
        rep = core.det_identity_probe_report(rec)
        assert rep["consistent"], rec["key"]
        assert rep["nonzero_probe_count"] >= 4
        mats = core.record_slice_matrices(rec)
        assert len(mats) == rec["order"]
        assert all(core.mat_rank(M, rec["field"]) == rec["order"] for M in mats)
    # squarefreeness iff trivial abelian
    for rec in core.RECORDS:
        pat = core.determinant_factor_pattern(rec)
        is_triv_abel = rec["abelian"] and rec["d_alg"] == 1
        assert pat["squarefree_det"] is is_triv_abel, rec["key"]
    pat = {k: core.determinant_factor_pattern(core.RECORD_BY_KEY[k]) for k in
           ("T_F2_2_pauli", "T_F2_3_k1", "T_F2_4_k1", "T_F2_4_k2",
            "T_Z3_2_nondeg", "T_D4_trivial", "T_Q8_trivial")}
    assert pat["T_F2_2_pauli"]["det_is_square"]
    assert pat["T_F2_3_k1"]["det_is_square"]
    assert pat["T_F2_3_k1"]["quadratic_blocks"]["all_irreducible"]
    assert pat["T_F2_3_k1"]["quadratic_blocks"]["pairwise_distinct_up_to_scalar"]
    assert pat["T_F2_4_k1"]["det_is_square"] and not pat["T_F2_4_k1"]["det_is_fourth_power"]
    assert pat["T_F2_4_k1"]["quadratic_blocks"]["pairwise_distinct_up_to_scalar"]
    assert pat["T_F2_4_k2"]["det_is_fourth_power"]
    assert pat["T_Z3_2_nondeg"]["det_is_cube"]
    assert not pat["T_D4_trivial"]["det_is_square"] and pat["T_D4_trivial"]["max_factor_multiplicity_lower_bound"] == 2
    assert not pat["T_Q8_trivial"]["det_is_square"]
    # D4/Q8 pattern same
    assert pat["T_D4_trivial"]["factor_pattern_n1"] == pat["T_Q8_trivial"]["factor_pattern_n1"]


def test_balanced_rigidity_counterexample():
    rep = core.balanced_rigidity_counterexample_report()
    assert rep["GHZ_3"]["ok"] and rep["GHZ_4"]["ok"]
    for key in ("GHZ_3", "GHZ_4"):
        assert rep[key]["transformed_equals_original"]
        assert rep[key]["all_local_maps_invertible"]
        assert rep[key]["party0_map_non_unitary"]
    # D4/Q8 PT traces agree (negative)
    for key in ("T_D4_trivial", "T_Q8_trivial"):
        tr = core.pt_trace_powers_direct(core.RECORD_BY_KEY[key], [2, 3])
        assert tr == {"2": "512", "3": "2560"}


def test_power_structure_and_equal_copy_separation():
    pe = core.f2_2_power2_equivalence_check()
    assert pe["T_F2_2_trivial"]["equals_target"] is True
    assert pe["T_F2_2_pauli"]["equals_target"] is True
    assert pe["T_F2_2_trivial"]["power2_support"] == 256
    # PT n=2 matches F2^4 targets
    assert RESULTS["power_structure"]["pt_rank_multiplicativity"]["checked_against_power2_targets"]
    pairs = RESULTS["power_structure"]["equal_copy_separation_table"]
    sep = [p for p in pairs if p["factors_differ_n1"]]
    assert len(sep) == 11
    alln = [p for p in pairs if p["factors_differ_all_n"]]
    assert len(alln) == 10
    assert RESULTS["power_structure"]["all_n_open_pairs"] == [["T_F2_4_k1", "T_F2_4_k2"]]
    # all n=1 separated pairs match PT-separated pairs
    pt_pairs = {tuple(sorted(p["pair"])) for p in
                RESULTS["pt_invariants"]["separated_pairs_by_pt_rank"]}
    det_pairs = {tuple(sorted(p["pair"])) for p in sep}
    assert pt_pairs == det_pairs


def test_degeneration_obstructions():
    obs = RESULTS["degeneration"]["obstructed_directed_pairs"]
    assert len(obs) == RESULTS["degeneration"]["obstructed_count"] == 11
    table = {(p["source"], p["target"]): p["obstructed"]
             for p in RESULTS["degeneration"]["obstructed_directed_pairs"]}
    # also inspect all directed pairs from core includes unobstructed
    all_pairs = core.degeneration_obstruction_report()
    table_all = {(p["source"], p["target"]): p["obstructed"] for p in all_pairs}
    assert table_all[("T_F2_2_pauli", "T_C4_trivial")] is True
    assert table_all[("T_F2_2_pauli", "T_F2_2_trivial")] is True
    assert table_all[("T_F2_4_k2", "T_F2_4_k1")] is True
    assert table_all[("T_Z3_2_nondeg", "T_Z3_2_trivial")] is True
    assert table_all[("T_D4_trivial", "T_F2_3_trivial")] is True
    assert table_all[("T_F2_3_k1", "T_D4_trivial")] is True


def test_fourier_class_k_and_ledger():
    fc = core.f2_2_cocycle_fourier_report()
    assert fc["cocycle_count"] == 16
    assert fc["support_distribution"] == {"16": 1, "64": 9, "256": 6}
    assert fc["supports_in_beta_rank_0"] == ["16", "64", "256"]
    assert fc["by_beta_rank"]["0"] == {"16": 1, "64": 3, "256": 4}
    assert fc["by_beta_rank"]["2"] == {"64": 6, "256": 2}
    # canonical supports
    cf = RESULTS["fourier_invariants"]["canonical_representative_supports"]
    assert cf["T_F2_2_trivial"]["support"] == 16
    assert cf["T_F2_2_pauli"]["support"] == 64
    assert cf["T_F2_3_trivial"]["support"] == 64
    assert cf["T_F2_3_k1"]["support"] == 256
    assert cf["T_Z3_2_trivial"]["support"] == 81
    assert cf["T_Z3_2_nondeg"]["support"] == 729
    # class-K profiles
    ck = RESULTS["spectral_blindness"]["class_k_values"]
    for key, v in ck.items():
        d = v["order"]
        assert v["canonical_ranks"] == [d, d, d * d, d, d * d, d, d]
    # asymptotic ledger open
    led = RESULTS["asymptotic_ledger"]
    assert len(led["matched_pair_asymptotic_ledger"]) == 11
    assert all(x["standard_asymptotic_restriction_status"] == "open"
               for x in led["matched_pair_asymptotic_ledger"])
    assert led["no_unconditional_asymptotic_separation_claimed"] is True
    assert len(RESULTS["open_ledger"]) >= 5
    assert len(RESULTS["residual_risks"]) >= 4
    # startup ids present
    sw = RESULTS["startup_web_search"]
    assert sw["web_search"][0]["response_id"] == "my0ynzh61gvrju"
    assert len(sw["fetch_content"]) == 5
