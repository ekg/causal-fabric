"""Tests for the Round-19 R19MANA independent manuscript audit lane."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from experiments.round19_manuscript_audit import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round19_manuscript_audit"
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


def test_results_schema_manifest_and_determinism():
    assert RESULTS["lane"] == "round19_manuscript_audit"
    assert RESULTS["owner"] == "round19-manuscript-audit"
    assert RESULTS["round"] == 19
    assert RESULTS["prefix"] == "R19MANA-"
    assert RESULTS["command"] == (
        "python3 -m experiments.round19_manuscript_audit.run_all")
    assert RESULTS["test_command"] == (
        "python3 -m pytest -q tests/test_round19_manuscript_audit.py")
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert "tests/test_round19_manuscript_audit.py" in MANIFEST["source_sha256"]
    assert "experiments/round19_manuscript_audit/notes.md" in MANIFEST["source_sha256"]
    assert "experiments/round19_manuscript_audit/claims.tsv" in MANIFEST["source_sha256"]
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 9
    assert MANIFEST["claim_count"] == 15
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2)
               + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 15
    allowed = {"proved", "independently reproduced", "qualified",
               "conjectural", "refuted", "open", "attested", "negative"}
    for i, r in enumerate(rows[1:], 1):
        assert len(r) == 9, r[0]
        assert r[0] == "R19MANA-%02d" % i
        assert r[2] in allowed
        assert r[7] == "round19-manuscript-audit"
        assert r[8] == "19"
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_banned_tokens():
    assert not _has_float(RESULTS)
    banned = ["num" + "py", "sci" + "py", "import " + "random",
              "import " + "time", "date" + "time", "math." + "log",
              "math." + "sqrt", "fl" + "oat("]
    for rel in ["experiments/round19_manuscript_audit/core.py",
                "experiments/round19_manuscript_audit/sections.py",
                "experiments/round19_manuscript_audit/run_all.py"]:
        text = (ROOT / rel).read_text()
        for tok in banned:
            assert tok not in text, (rel, tok)
    for rel in ["experiments/round19_manuscript_audit/core.py",
                "experiments/round19_manuscript_audit/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "from " + "experiments" not in text
        assert "import " + "experiments" not in text
        assert "import " + "round19_" not in text
    blob = json.dumps(RESULTS)
    assert "fl" + "oat(" not in blob


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 9
    assert all(x["ok"] for x in checks), [x["id"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["checks_failed"] == 0
    assert RESULTS["summary"]["checks_passed"] == 9
    assert RESULTS["summary"]["numeric_claims_total"] == 64
    assert RESULTS["summary"]["numeric_claims_failed"] == 0
    assert RESULTS["summary"]["verdict_count"] == 15
    assert RESULTS["summary"]["discrepancy_count"] == 15
    assert RESULTS["summary"]["discrepancy_by_severity"] == {
        "high": 1, "low": 7, "moderate": 7}


def test_structure_proof_qed_audit():
    st = RESULTS["structure_audit"]
    assert st["theorem_block_count"] == 19
    assert st["qed_total"] == 18
    assert st["orphan_qed_lines"] == []
    assert st["numbering_ok"] is True
    assert st["placeholders"] == {}
    assert st["unprotected_blocks"] == [
        {"kind": "Theorem", "number": "7.2", "line": 667}]
    assert st["blocks_without_claim_ref"] == [
        {"kind": "Proposition", "number": "5.2", "line": 501}]
    assert st["blocks_with_tier_tag"] == []
    assert st["editorial"]["mangled_sentence_question"] == [328]
    assert st["editorial"]["theorems_2_4_range_citation"] == [805]
    assert st["references_present"]["core_audit"] is True
    assert st["references_present"]["applied_audit"] is True


def test_numeric_crosscheck_and_spot_checks():
    nc = RESULTS["numeric_crosscheck"]
    assert nc["total"] == len(nc["rows"]) == 64
    assert nc["failed"] == 0
    assert nc["failed_ids"] == []
    assert nc["probe_ids"] == ["P06"]
    probe = [r for r in nc["rows"] if r["id"] == "P06"][0]
    assert probe["expected"] == "10.1109/18.681320"
    assert probe["actual"] == "10.1109/18.681318"
    spot = RESULTS["spot_checks"]
    assert all(v["ok"] for v in spot.values())
    assert spot["partition_meet_prop_2_4"]["meet_classes"] == 3
    t = spot["three_edge_kernel_gap_theorem_4_2"]
    assert t["triples_total"] == 3375
    assert t["feasible_tuples_total"] == 1039
    assert t["feasible_tuples_product_le_4"] == 0
    assert t["min_realizable_product"] == 8
    assert t["r1_lp_optimum_bits"] == "2"
    assert t["gap_bits_from_lp"] == 1
    ing = spot["ingleton_8_point_theorem_5_3"]
    assert ing["joint_class_counts_mask_1_to_15"] == [
        4, 3, 5, 3, 5, 4, 6, 3, 5, 5, 6, 6, 6, 7, 7]
    assert ing["ingleton_lhs_product"] == 2592
    assert ing["ingleton_rhs_product"] == 2500
    assert ing["class_count_submodularity_violations"] == 2
    q6 = spot["q6_factors_theorem_6_2"]
    assert q6["max_classes_sequence"] == [6, 3, 2]
    assert q6["sum_classes_sequence"] == [6, 5, 6]
    assert q6["M2_min_k"] == 3
    assert q6["M2_min_product"] == 8
    assert q6["M2_penalty_ratio"] == "4/3"
    r150 = spot["rule150_ring_n_4_5_6_7_8"]
    assert r150["ok"] is True
    rows = {r["n"]: r for r in r150["rows"]}
    assert rows[4]["P_eq_Q"] is True
    assert rows[6]["invertible"] is False and rows[6]["rank"] == 4
    assert [rows[n]["rank"] for n in (4, 5, 6, 7, 8)] == [4, 5, 4, 7, 8]
    assert [rows[n]["q_support_size"] for n in (5, 7, 8)] == [3, 5, 5]
    assert [rows[n]["q_radius"] for n in (5, 7, 8)] == [2, 3, 3]
    assert [rows[n]["D1_Q"] for n in (5, 7, 8)] == [2, 6, 3]
    andc = spot["and_on_f2_2_prop_5_2"]
    assert andc["class_count"] == 2
    assert andc["fiber_sizes"] == [1, 3]
    assert andc["period_subspace"] == [0]
    assert andc["ok"] is True


def test_manifest_verification_and_root_claims():
    mv = RESULTS["manifest_verification"]
    assert mv["ok"] is True
    assert len(mv["lanes"]) == 8
    assert mv["total_hashes_checked"] == 64
    assert mv["mismatches"] == []
    assert [x["lane"] for x in mv["schema_issues"]] == [
        "round19_resource", "round19_cybernetics"]
    rc = RESULTS["root_claims"]
    assert rc["r19_row_count"] == 96
    assert rc["bad_statuses"] == []
    assert rc["manuscript_claim_refs_missing"] == []
    assert rc["lane_claim_counts"]["claim_counts"] == {
        "round19_foundation": 12, "round19_distinctions": 13,
        "round19_gap": 12, "round19_algebra": 9, "round19_resource": 9,
        "round19_ca_recovery": 13, "round19_cybernetics": 12,
        "round19_prior_art": 16}
    bad = rc["lane_claim_counts"]["bad_claims"]
    assert len(bad) == 9
    assert all(b[0] == "round19_gap" for b in bad)
    assert all(rc["cited_test_counts_match"].values())
    for entry in RESULTS["input_snapshot"]["root_files"]:
        p = ROOT / entry["path"]
        assert p.exists(), entry["path"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == entry["sha256"]
    tokens = RESULTS["manuscript_tokens"]
    assert all(tokens.values()), [k for k, v in tokens.items() if not v]


def test_verdict_discrepancy_and_coordinator_fixes():
    verdicts = RESULTS["verdict_ledger"]
    assert len(verdicts) == 15
    allowed = {"confirmed", "qualified", "refuted", "open"}
    for v in verdicts:
        assert v["verdict"] in allowed
        assert v["evidence"].strip()
    counts = {k: sum(1 for v in verdicts if v["verdict"] == k)
              for k in allowed}
    assert counts == {"confirmed": 6, "qualified": 8, "refuted": 0, "open": 1}
    disc = RESULTS["discrepancy_register"]
    assert len(disc) == 15
    assert [d["id"] for d in disc] == ["D%02d" % i for i in range(1, 16)]
    for d in disc:
        assert d["severity"] in {"high", "moderate", "low"}
        assert d["location"].strip()
        assert d["finding"].strip()
        assert d["remediation"].strip()
    assert [d["id"] for d in disc if d["severity"] == "high"] == ["D01"]
    moderated = [d["id"] for d in disc if d["severity"] == "moderate"]
    assert moderated == ["D02", "D03", "D04", "D05", "D06", "D07", "D08"]
    assert [d["id"] for d in disc if d["severity"] == "low"] == [
        "D09", "D10", "D11", "D12", "D13", "D14", "D15"]
    fixes = RESULTS["coordinator_fixes"]
    assert len(fixes) == 7
    assert any("D01" in x and "manuscript_necessary_organization.md" in x
               for x in fixes)
    hist = RESULTS["historical_preservation"]
    assert hist["base_commit"] == "acfe8ce"
    assert hist["head_adds_only_manuscript"] is True
    assert hist["round19_claim_rows_preserved"] == 96
    assert len(hist["prior_art_findings_preserved"]) == 2
    assert len(RESULTS["residual_risks"]) == 6
